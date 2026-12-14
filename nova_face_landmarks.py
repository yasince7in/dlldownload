"""Optional local single-face landmark extraction, without model downloads."""
from pathlib import Path
from nova_mouth_motion import motion_samples

def extract(video,model_path):
    import cv2
    import mediapipe as mp
    model=Path(model_path).resolve(strict=True)
    options=mp.tasks.vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,num_faces=2)
    capture=cv2.VideoCapture(str(video))
    try:
        fps=capture.get(cv2.CAP_PROP_FPS)
        if not capture.isOpened() or not 0<fps<=240:
            raise ValueError("Invalid video or frame rate")
        frames=[]
        with mp.tasks.vision.FaceLandmarker.create_from_options(options) as detector:
            index=0
            while True:
                ok,frame=capture.read()
                if not ok: break
                t=index/fps
                index+=1
                rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
                result=detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb),round(t*1000))
                points=None
                if len(result.face_landmarks)==1:
                    h,w=frame.shape[:2]
                    points=[(p.x*w,p.y*h) for p in result.face_landmarks[0]]
                frames.append((t,points))
        return motion_samples(frames)
    finally:
        capture.release()
