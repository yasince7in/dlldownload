"""Run a trusted, locally installed lip-sync wrapper. No cloud credentials."""
import argparse
import json
import subprocess
import shutil
import tempfile
from pathlib import Path

def synchronize(video, audio, output, engine):
    video, audio, engine = (Path(p).resolve(strict=True) for p in (video, audio, engine))
    target = Path(output).resolve()
    if target.suffix.lower() != ".mp4" or target.exists():
        raise ValueError("Choose a new MP4 output")
    if not all(p.is_file() for p in (video, audio, engine)):
        raise ValueError("Input files and engine are required")
    if not shutil.which("ffprobe"):
        raise RuntimeError("Install FFprobe")
    with tempfile.TemporaryDirectory() as directory:
        staged = Path(directory) / "synced.mp4"
        subprocess.run([str(engine), "--video", str(video), "--audio", str(audio), "--output", str(staged)], check=True, timeout=3600)
        result = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(staged)], check=True, capture_output=True, timeout=30)
        streams = json.loads(result.stdout)["streams"]
        if not {"video", "audio"}.issubset({s.get("codec_type") for s in streams}):
            raise ValueError("Engine output must contain video and audio")
        with staged.open("rb") as source, target.open("xb") as destination:
            shutil.copyfileobj(source, destination)
    return target

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("video", "audio", "output", "engine"):
        p.add_argument("--" + name, required=True)
    a = p.parse_args()
    print(synchronize(a.video, a.audio, a.output, a.engine))
