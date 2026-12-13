"""Assemble approved narrated scenes without discarding synchronized audio."""
import shutil
import subprocess
import tempfile
from pathlib import Path
from quality import evaluate

def assemble_movie(clips, output):
    sources = [Path(p).resolve(strict=True) for p in clips]
    target = Path(output).resolve()
    if not 1 <= len(sources) <= 100 or target.exists() or target.suffix.lower() != ".mp4":
        raise ValueError("Provide 1 to 100 clips and a new MP4 output")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("Install FFmpeg")
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for i, source in enumerate(sources):
            subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-i", str(source),
                "-map", "0:v:0", "-map", "0:a:0",
                "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2",
                "-af", "apad", "-shortest", str(root / f"{i}.mp4")], check=True, timeout=1800)
        manifest = root / "clips.txt"
        manifest.write_text("".join(f"file '{i}.mp4'\n" for i in range(len(sources))), encoding="utf-8")
        staged = root / "final.mp4"
        subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-f", "concat", "-safe", "1", "-i", str(manifest), "-c", "copy", "-movflags", "+faststart", str(staged)], check=True, timeout=1800)
        report = evaluate(staged)
        if not report["technical_pass"]:
            raise RuntimeError("Final movie failed technical quality checks: " + str(report["issues"]))
        with staged.open("rb") as src, target.open("xb") as dst:
            shutil.copyfileobj(src, dst)
    return target

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True)
    p.add_argument("clips", nargs="+")
    a = p.parse_args()
    print(assemble_movie(a.clips, a.output))
