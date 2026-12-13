"""Assemble already rendered scene clips with a local FFmpeg installation."""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

def assemble(clips, output):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("Install FFmpeg first")
    sources = [Path(p).resolve(strict=True) for p in clips]
    target = Path(output).resolve()
    if not sources or target in sources:
        raise ValueError("Provide clips and a separate output path")
    if target.suffix.lower() != ".mp4":
        raise ValueError("Output must be MP4")
    if target.exists():
        raise FileExistsError(target)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for i, source in enumerate(sources):
            subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-i", str(source),
                "-map", "0:v:0", "-an", "-vf",
                "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(root / f"{i}.mp4")], check=True)
        manifest = root / "clips.txt"
        manifest.write_text("".join(f"file '{i}.mp4'\n" for i in range(len(sources))), encoding="utf-8")
        subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-n", "-f", "concat", "-safe", "1",
            "-i", str(manifest), "-c", "copy", "-movflags", "+faststart", str(target)], check=True)
    return target

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    parser.add_argument("clips", nargs="+")
    args = parser.parse_args()
    print(assemble(args.clips, args.output))
