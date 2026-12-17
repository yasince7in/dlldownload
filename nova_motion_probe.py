import os
os.environ["MPLBACKEND"] = "Agg"
import argparse
import json
from pathlib import Path
from contextlib import ExitStack
import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

def analyze(video, models, output):
    models = Path(models)
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise RuntimeError("Cannot open video")
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps > 0:
        cap.release()
        raise RuntimeError("Invalid video FPS")
    mode = vision.RunningMode.VIDEO
    rows = []
    def points(groups):
        return [[[p.x,p.y,p.z] for p in group] for group in groups]
    try:
        with ExitStack() as stack:
            face = stack.enter_context(vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=str(models/"face_landmarker.task")),running_mode=mode)))
            pose = stack.enter_context(vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path=str(models/"pose_landmarker_full.task")),running_mode=mode)))
            hand = stack.enter_context(vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(base_options=BaseOptions(model_asset_path=str(models/"hand_landmarker.task")),running_mode=mode,num_hands=2)))
            last = -1
            while True:
                ok, frame = cap.read()
                if not ok: break
                ts = max(last+1, round(len(rows)*1000/fps))
                last = ts
                img = mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
                face_result = face.detect_for_video(img, ts)
                pose_result = pose.detect_for_video(img, ts)
                hand_result = hand.detect_for_video(img, ts)
                rows.append({
                    "ms": ts,
                    "face": points(face_result.face_landmarks),
                    "pose": points(pose_result.pose_landmarks),
                    "pose_visibility": [[p.visibility for p in group] for group in pose_result.pose_landmarks],
                    "pose_presence": [[p.presence for p in group] for group in pose_result.pose_landmarks],
                    "hands": points(hand_result.hand_landmarks),
                    "handedness": [[{"label": c.category_name, "score": c.score} for c in group]
                                   for group in hand_result.handedness],
                })
    finally:
        cap.release()
    if not rows: raise RuntimeError("No decoded frames")
    summary = {"frames":len(rows),"fps":fps,**{k+"_detected_frames":sum(bool(r[k]) for r in rows) for k in ("face","pose","hands")}}
    Path(output).write_text(json.dumps({"summary":summary,"frames":rows}),encoding="utf-8")
    return summary

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--models",default="models/motion")
    p.add_argument("--output",default="motion.json")
    a=p.parse_args()
    print(json.dumps(analyze(a.video,a.models,a.output),indent=2))
