"""Run a complete project with trusted local executable adapters."""
import argparse
import math
import hashlib
import json
import subprocess
from pathlib import Path
from scene_pipeline import produce_scene
from final_movie import assemble_movie
from continuity import fingerprint
from postproduction import postproduce
from auto_foley import prepare
from speech_quality import check_dialogue
from functools import partial
from face_quality import evaluate as face_evaluate
from voice_quality import compare as voice_compare

def run_project(config, workspace, produce=produce_scene, assemble=assemble_movie):
    root = Path(workspace).resolve()
    root.mkdir(parents=True, exist_ok=True)
    scenes = config["scenes"]
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 100:
        raise ValueError("Expected 1 to 100 scenes")
    for scene in scenes:
        if not isinstance(scene, dict) or not all(isinstance(scene.get(k), str) and scene[k].strip() for k in ("prompt", "dialogue")):
            raise ValueError("Every scene needs prompt and dialogue")
    keys = ("render_engine", "lip_engine", "quality_engine")
    paths = {k: Path(config[k]).resolve(strict=True) for k in keys}
    hashes = {k: fingerprint(p) for k,p in paths.items()}
    cast = config.get("characters")
    if cast is None:
        cast = {"default": {k:config[k] for k in ("voice_model","reference","expressive_engine","voice_reference","pace") if k in config}}
    if not isinstance(cast,dict) or not 1 <= len(cast) <= 32:
        raise ValueError("Expected 1 to 32 characters")
    assets = {}
    for name, character in cast.items():
        if not isinstance(name,str) or not name.strip() or not isinstance(character,dict):
            raise ValueError("Invalid character")
        voice = Path(character["voice_model"]).resolve(strict=True) if not character.get("expressive_engine") else None
        reference = Path(character["reference"]).resolve(strict=True)
        assets[name] = (voice,reference)
        if voice is None:
            engine=Path(character["expressive_engine"]).resolve(strict=True)
            voice_ref=Path(character["voice_reference"]).resolve(strict=True)
            hashes["cast:"+name]=[fingerprint(engine),fingerprint(voice_ref),fingerprint(reference)]
        else:
            hashes["cast:"+name] = [fingerprint(voice),fingerprint(reference),fingerprint(Path(str(voice)+".json"))]
    for scene in scenes:
        if scene.get("character","default") not in assets:
            raise ValueError("Unknown scene character")
    def scene_pace(scene):
        value=scene.get('pace',cast[scene.get('character','default')].get('pace',1.0))
        if type(value) not in (int,float) or not math.isfinite(value) or not 0.7<=value<=1.4:
            raise ValueError('Invalid scene speech pace')
        return value
    for scene in scenes: scene_pace(scene)
    options = {}
    if config.get("speech_model"):
        model = Path(config["speech_model"]).resolve(strict=True)
        if not model.is_dir():
            raise ValueError("Speech model must be a local directory")
        hashes["speech_model"] = {p.relative_to(model).as_posix(): fingerprint(p) for p in sorted(model.rglob("*")) if p.is_file()}
        options["speech_check"] = partial(check_dialogue, model_path=model, max_wer=config.get("max_wer", 0.15), device=config.get("speech_device", "cpu"))
    if config.get("face_detector") or config.get("face_recognizer"):
        detector = Path(config["face_detector"]).resolve(strict=True)
        recognizer = Path(config["face_recognizer"]).resolve(strict=True)
        hashes.update(face_detector=fingerprint(detector), face_recognizer=fingerprint(recognizer))
        options["face_check"] = partial(face_evaluate, detector_model=detector, recognizer_model=recognizer, threshold=config["face_threshold"])
    if config.get("speaker_model"):
        speaker = Path(config["speaker_model"]).resolve(strict=True)
        if not speaker.is_dir():
            raise ValueError("Speaker model must be a directory")
        hashes["speaker_model"] = {p.relative_to(speaker).as_posix(): fingerprint(p) for p in sorted(speaker.rglob("*")) if p.is_file()}
        options["voice_check"] = partial(voice_compare, model_path=speaker, threshold=config["speaker_threshold"])
    signature = hashlib.sha256(json.dumps([config, hashes], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    lock = root / "production.lock"
    with lock.open("x"):
        pass
    try:
        journal = root / "progress.json"
        state = json.loads(journal.read_text()) if journal.exists() else {"signature": signature, "scenes": {}}
        if state["signature"] != signature:
            raise ValueError("Project inputs changed; use a new workspace")
        def save():
            temp = root / "progress.tmp"
            temp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
            temp.replace(journal)
        save()
        clips = []
        for i, scene in enumerate(scenes):
            key = str(i)
            target = root / f"scene-{i:03}.mp4"
            prior = state["scenes"].get(key, {})
            if prior.get("accepted") is True and target.is_file() and prior.get("sha256") == fingerprint(target):
                clips.append(target)
                continue
            if target.exists():
                raise RuntimeError("Unverified existing scene: " + str(target))
            voice, reference = assets[scene.get("character","default")]
            def render(attempt, output):
                subprocess.run([str(paths["render_engine"]), "--prompt", scene["prompt"], "--reference", str(reference), "--attempt", str(attempt), "--output", str(output)], check=True, timeout=7200)
            scene_options=dict(options)
            character=cast[scene.get("character","default")]
            if character.get("expressive_engine"):
                scene_options.update(expressive_engine=character["expressive_engine"],voice_reference=character["voice_reference"],emotion=scene.get("emotion","neutral"))
            if scene_pace(scene)!=1.0: scene_options["pace"]=scene_pace(scene)
            report = produce(render, scene["dialogue"], voice, reference, paths["lip_engine"], paths["quality_engine"], config["thresholds"], target, **scene_options)
            state["scenes"][key] = report
            if report.get("accepted") is not True:
                save()
                return {"completed": False, "failed_scene": i, "progress": state}
            report["sha256"] = fingerprint(target)
            save()
            clips.append(target)
        final = root / "movie.mp4"
        if final.exists():
            if state.get("movie_sha256") != fingerprint(final):
                raise RuntimeError("Unverified existing movie")
        else:
            assemble(clips, final)
            state["movie_sha256"] = fingerprint(final)
            save()
        final = postproduce(prepare(config, clips, root), final)
        return {"completed": True, "movie": str(final)}
    finally:
        lock.unlink()

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("config", type=Path)
    p.add_argument("workspace", type=Path)
    a = p.parse_args()
    result = run_project(json.loads(a.config.read_text(encoding="utf-8")), a.workspace)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["completed"] else 1)
