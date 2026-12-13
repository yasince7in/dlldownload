"""Finish pre-rendered clips with local narration and FFmpeg."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from render import assemble
from voice import synthesize
from audio_mux import mux

def finish(scenes, model, output):
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 100:
        raise ValueError("Provide 1 to 100 scenes")
    target = Path(output).resolve()
    if target.suffix.lower() != ".mp4" or target.exists():
        raise ValueError("Provide a new MP4 output")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("Install FFmpeg")
    for scene in scenes:
        if not isinstance(scene, dict) or not isinstance(scene.get("dialogue"), str) or not scene["dialogue"].strip():
            raise ValueError("Each scene requires dialogue and clip")
        if not isinstance(scene.get("clip"), str) or not Path(scene["clip"]).is_file():
            raise ValueError("Missing clip")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for i, scene in enumerate(scenes):
            silent = assemble([scene["clip"]], root / f"silent{i}.mp4")
            speech = synthesize(scene["dialogue"], model, root / f"voice{i}.wav")
            mux(silent, speech, root / f"scene{i}.mp4")
        manifest = root / "clips.txt"
        manifest.write_text("".join(f"file 'scene{i}.mp4'\n" for i in range(len(scenes))), encoding="utf-8")
        subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-n", "-f", "concat", "-safe", "1", "-i", str(manifest), "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart", str(root / "finished.mp4")], check=True, timeout=1800)
        with (root / "finished.mp4").open("rb") as source, target.open("xb") as destination:
            shutil.copyfileobj(source, destination)
    return target

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(finish(json.loads(args.manifest.read_text(encoding="utf-8")), args.model, args.output))
