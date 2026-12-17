"""Nova body motion quality gate and CPU skeleton preview. Not a character renderer."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import tempfile
import os

POSE_EDGES=((11,12),(11,13),(13,15),(12,14),(14,16),(11,23),(12,24),(23,24),
            (23,25),(25,27),(24,26),(26,28),(27,29),(29,31),(27,31),
            (28,30),(30,32),(28,32),(0,11),(0,12))
HAND_EDGES=tuple((base+j,base+j+1) for base in (1,5,9,13,17) for j in range(3))+tuple((0,b) for b in (1,5,9,13,17)) 
GROUPS={"torso":(11,12,23,24),"arms":(13,14,15,16),"legs":(25,26,27,28),"feet":(29,30,31,32)}


def visible_pose(frame, threshold=.5):
    if not frame.get("pose") or not frame.get("pose_visibility"):
        return {}
    points=frame["pose"][0]
    visibility=frame["pose_visibility"][0]
    presence=frame.get("pose_presence")
    confidence=presence[0] if presence else [1]*len(points)
    found={}
    for i,(p,v,c) in enumerate(zip(points,visibility,confidence)):
        if len(p)<2 or v is None or c is None:
            continue
        x,y=p[:2]
        if all(math.isfinite(z) for z in (x,y,v,c)) and 0<=x<=1 and 0<=y<=1 and min(v,c)>=threshold:
            found[i]=(x,y)
    return found


def report(data):
    frames=data["frames"]
    if not frames or not any("pose_visibility" in f for f in frames):
        raise ValueError("Regenerate motion.json with the updated Nova motion probe.")
    fps=float(data["summary"]["fps"])
    if not math.isfinite(fps) or fps<=0:
        raise ValueError("Invalid source FPS")
    counts={k:0 for k in GROUPS}
    all_count=0
    for f in frames:
        valid=visible_pose(f)
        ready={k:all(i in valid for i in joints) for k,joints in GROUPS.items()}
        for k,ok in ready.items():
            counts[k]+=ok
        all_count+=all(ready.values())
    n=len(frames)
    percentages={k:round(100*v/n,2) for k,v in counts.items()}
    percentages["full_body"]=round(100*all_count/n,2)
    percentages["hands_detected"]=round(100*sum(bool(f.get("hands")) for f in frames)/n,2)
    return {"frames":n,"fps":fps,"coverage_percent":percentages,
            "full_body_candidate":percentages["full_body"]>=80 and fps>=20,
            "note":"Coverage checks visibility and frame bounds; not animation quality."}


def preview(video, motion, output):
    import cv2
    import numpy as np
    video,motion,output=map(Path,(video,motion,output))
    if output.exists() or output.resolve() in (video.resolve(),motion.resolve()):
        raise FileExistsError("Choose a new preview path")
    data=json.loads(motion.read_text(encoding="utf-8"))
    result=report(data)
    frames=data["frames"]
    cap=cv2.VideoCapture(str(video))
    writer=None
    try:
        if not cap.isOpened():
            raise RuntimeError("Cannot open video")
        w,h,fps=int(cap.get(3)),int(cap.get(4)),cap.get(5)
        if min(w,h)<=0 or not math.isfinite(fps) or fps<=0 or abs(fps-result["fps"])>max(.05,fps*.005):
            raise ValueError("Source video does not match motion FPS or dimensions")
        height=480
        width=max(2,round(w*height/h/2)*2)
        output.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as folder:
            raw=Path(folder)/"raw.mp4"
            final=Path(folder)/"preview.mp4"
            writer=cv2.VideoWriter(str(raw),cv2.VideoWriter_fourcc(*"mp4v"),fps,(width*2,height))
            if not writer.isOpened():
                raise RuntimeError("Cannot open video writer")
            i=0
            while True:
                ok,image=cap.read()
                if not ok: break
                if i>=len(frames):
                    raise ValueError("Video has more frames than motion data")
                image=cv2.resize(image,(width,height))
                blank=np.zeros_like(image)
                f=frames[i]
                pose=visible_pose(f)
                def px(p): return (min(width-1,max(0,round(p[0]*(width-1)))),min(height-1,max(0,round(p[1]*(height-1)))))
                def draw(points,edges,color):
                    for canvas in (image,blank):
                        for a,b in edges:
                            if a in points and b in points:
                                cv2.line(canvas,px(points[a]),px(points[b]),color,2,cv2.LINE_AA)
                        for p in points.values():
                            cv2.circle(canvas,px(p),3,color,-1,cv2.LINE_AA)
                draw(pose,POSE_EDGES,(80,220,80))
                for hand in f.get("hands",[]):
                    pts={j:(p[0],p[1]) for j,p in enumerate(hand) if len(p)>=2 and all(math.isfinite(x) and 0<=x<=1 for x in p[:2])}
                    draw(pts,HAND_EDGES,(50,190,255))
                writer.write(np.hstack((image,blank)))
                i+=1
            writer.release()
            writer=None
            if i!=len(frames):
                raise ValueError("Video/motion frame mismatch")
            subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",str(raw),"-c:v","libx264",
                            "-pix_fmt","yuv420p","-an","-movflags","+faststart",str(final)],check=True)
            if not final.is_file() or not final.stat().st_size:
                raise RuntimeError("Empty preview")
            if output.exists():
                raise FileExistsError(output)
            os.replace(final,output)
        return {**result,"preview":str(output)}
    finally:
        cap.release()
        if writer is not None: writer.release()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("video",type=Path)
    p.add_argument("motion",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    print(json.dumps(preview(a.video,a.motion,a.output),indent=2))
