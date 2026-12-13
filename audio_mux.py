"""Attach narration to a video using FFmpeg, padding or trimming audio to video length."""
import argparse
import shutil
import subprocess
from pathlib import Path

def mux(video, audio, output):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("Install FFmpeg")
    video, audio = (Path(p).resolve(strict=True) for p in (video, audio))
    output = Path(output).resolve()
    if output.suffix.lower() != ".mp4" or output in (video, audio):
        raise ValueError("Use a separate MP4 output")
    subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-n", "-i", str(video),
                    "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-af", "apad",
                    "-shortest", "-movflags", "+faststart", str(output)], check=True)
    return output

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video")
    p.add_argument("audio")
    p.add_argument("output")
    a = p.parse_args()
    print(mux(a.video, a.audio, a.output))
