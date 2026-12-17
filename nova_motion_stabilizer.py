"""CPU-only driving video stabilizer; consumes Nova motion probe JSON."""
import argparse
import json
import math
import os
from pathlib import Path
import statistics
import tempfile


def plan(data, max_zoom=1.25, smoothing=5):
    if not 1 <= max_zoom <= 1.5 or smoothing < 1 or smoothing % 2 == 0:
        raise ValueError("max_zoom must be 1..1.5; smoothing must be positive and odd")
    frames = data["frames"]
    if not frames:
        raise ValueError("No motion data")
    widths = []
    for frame in frames:
        xs = [float(p[0]) for p in frame["face"][0]] if frame.get("face") else []
        width = max(xs) - min(xs) if xs and all(map(math.isfinite, xs)) else 0
        widths.append(width if width > 0 else None)
    known = [i for i, value in enumerate(widths) if value is not None]
    if not known:
        raise ValueError("No valid face detections")
    # Interpolate missing observations; keep end values for boundary gaps.
    filled = [0.] * len(widths)
    for i in range(known[0] + 1):
        filled[i] = widths[known[0]]
    for a, b in zip(known, known[1:]):
        for i in range(a, b + 1):
            filled[i] = widths[a] + (widths[b] - widths[a]) * (i-a)/(b-a)
    for i in range(known[-1], len(widths)):
        filled[i] = widths[known[-1]]
    half = smoothing // 2
    smooth = [sum(filled[min(len(filled)-1, max(0, j))]
                  for j in range(i-half, i+half+1))/smoothing
              for i in range(len(filled))]
    fps = float(data["summary"]["fps"])
    if not math.isfinite(fps) or fps <= 0:
        raise ValueError("Invalid analysis FPS")
    reference = statistics.median(smooth[:max(1, round(2*fps))])
    # Only enlarge; never introduce artificial borders by zooming out.
    scales = [min(max_zoom, max(1.0, reference / x)) for x in smooth]
    return scales, {"frames": len(scales), "face_detected": len(known),
                    "fps": fps, "reference_width": reference,
                    "max_zoom": max(scales), "zoomed_frames": sum(s > 1.001 for s in scales)}


def stabilize(video, motion, output, max_zoom=1.25):
    import cv2
    video, motion, output = map(Path, (video, motion, output))
    if output.resolve() in (video.resolve(), motion.resolve()):
        raise ValueError("Output cannot overwrite inputs")
    if output.exists():
        raise FileExistsError("Choose a new output path: " + str(output))
    data = json.loads(motion.read_text(encoding="utf-8"))
    scales, report = plan(data, max_zoom)
    output.parent.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video))
    writer = None
    temp = None
    try:
        if not cap.isOpened():
            raise RuntimeError("Cannot open input video")
        w, h = int(cap.get(3)), int(cap.get(4))
        fps = cap.get(5)
        if w <= 0 or h <= 0 or not math.isfinite(fps) or fps <= 0:
            raise RuntimeError("Invalid video dimensions or FPS")
        if abs(fps-report["fps"]) > max(.05, fps*.005):
            raise ValueError("Analysis source FPS does not match video")
        with tempfile.TemporaryDirectory(prefix="nova-stabilize-", dir=output.parent) as folder:
            temp = Path(folder) / "render.mp4"
            writer = cv2.VideoWriter(str(temp),cv2.VideoWriter_fourcc(*"mp4v"),fps,(w,h))
            if not writer.isOpened():
                raise RuntimeError("Cannot open output writer")
            i = 0
            try:
                while True:
                    ok, frame = cap.read()
                    if not ok:
                        break
                    if i >= len(scales):
                        raise ValueError("Video has more frames than analysis")
                    matrix = cv2.getRotationMatrix2D((w/2,h/2),0,scales[i])
                    writer.write(cv2.warpAffine(frame,matrix,(w,h)))
                    i += 1
            finally:
                writer.release()
                writer = None
            if i != len(scales) or not temp.is_file() or temp.stat().st_size == 0:
                raise RuntimeError("Incomplete output or analysis/video frame mismatch")
            verify = cv2.VideoCapture(str(temp))
            try:
                if not verify.isOpened():
                    raise RuntimeError("Output cannot be decoded")
                decoded = 0
                while verify.read()[0]:
                    decoded += 1
                if decoded != i:
                    raise RuntimeError("Output frame count mismatch")
            finally:
                verify.release()
            # A hard link is unavailable on some Drive mounts; move only after validation.
            if output.exists():
                raise FileExistsError(output)
            os.replace(temp, output)
        return {**report, "output": str(output), "audio_preserved": False}
    finally:
        cap.release()
        if writer is not None:
            writer.release()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video")
    p.add_argument("motion")
    p.add_argument("output")
    p.add_argument("--max-zoom", type=float, default=1.25)
    args = p.parse_args()
    print(json.dumps(stabilize(args.video, args.motion, args.output, args.max_zoom), indent=2))


if __name__ == "__main__":
    main()
