"""Technical quality gate. Does not certify visual identity or lip alignment."""
import json
import math
import shutil
import subprocess
from pathlib import Path
from fractions import Fraction

def evaluate(path, min_width=1280, min_height=720, min_fps=24):
    path = Path(path).resolve(strict=True)
    probe, ffmpeg = shutil.which("ffprobe"), shutil.which("ffmpeg")
    if not probe or not ffmpeg:
        raise RuntimeError("Install FFmpeg and FFprobe")
    data = json.loads(subprocess.run([probe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], capture_output=True, check=True, timeout=30).stdout)
    return assess(data, min_width, min_height, min_fps, subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", str(path), "-map", "0:v:0", "-map", "0:a:0?", "-f", "null", "-"], capture_output=True, timeout=1800).returncode == 0)

def assess(data, min_width=1280, min_height=720, min_fps=24, decoded=False):
    issues = []
    video = next((s for s in data.get("streams", []) if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")), {})
    audio = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    if not video:
        issues.append("missing_video")
    if not audio:
        issues.append("missing_audio")
    if video.get("width", 0) < min_width or video.get("height", 0) < min_height:
        issues.append("low_resolution")
    try:
        fps = float(Fraction(video.get("avg_frame_rate", "0")))
    except (ValueError, ZeroDivisionError, TypeError):
        fps = 0
    if fps < min_fps:
        issues.append("low_frame_rate")
    try:
        duration = float(data.get("format", {}).get("duration", 0))
    except (ValueError, TypeError):
        duration = 0
    if not math.isfinite(duration) or duration <= 0:
        issues.append("invalid_duration")
    if not decoded:
        issues.append("decode_failed")
    return {"technical_pass": not issues, "issues": issues, "identity_verified": False, "lip_sync_verified": False, "release_ready": False}

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video")
    a = p.parse_args()
    report = evaluate(a.video)
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["technical_pass"] else 1)
