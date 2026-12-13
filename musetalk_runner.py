"""Run an installed MuseTalk inference checkout using a local configuration."""
import argparse
import json
import os
import subprocess
import tempfile
import shutil
from pathlib import Path

def run(video, audio, output, config):
    video, audio = (Path(p).resolve(strict=True) for p in (video, audio))
    target = Path(output).resolve()
    if target.exists() or target.suffix.lower() != ".mp4":
        raise ValueError("Choose a new MP4 output")
    root = Path(config["checkout"]).resolve(strict=True)
    python = Path(config["python"]).resolve(strict=True)
    # JSON is a valid YAML subset for the MuseTalk inference task config.
    with tempfile.TemporaryDirectory() as d:
        work = Path(d)
        task = work / "task.yaml"
        task.write_text(json.dumps({"task_0":{"video_path":str(video),"audio_path":str(audio)}}), encoding="utf-8")
        results = work / "results"
        results.mkdir()
        args = [str(python), "-m", "scripts.inference", "--inference_config", str(task), "--result_dir", str(results)]
        extra = config.get("extra_args", [])
        if not isinstance(extra, list) or not all(isinstance(x,str) for x in extra):
            raise ValueError("Invalid extra arguments")
        subprocess.run(args + extra, cwd=root, check=True, timeout=3600)
        clips = list(results.rglob("*.mp4"))
        if len(clips) != 1:
            raise RuntimeError("Expected exactly one MuseTalk result; check installed version and arguments")
        with clips[0].open("rb") as src, target.open("xb") as dst:
            shutil.copyfileobj(src,dst)
    return target

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("video","audio","output"):
        p.add_argument("--"+k, required=True)
    a = p.parse_args()
    config = json.loads(Path(os.environ["NOVA_MUSETALK_CONFIG"]).read_text(encoding="utf-8"))
    print(run(a.video,a.audio,a.output,config))
