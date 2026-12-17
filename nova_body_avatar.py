"""CPU 2D avatar proof of motion transfer. No photorealistic inference."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

from nova_pose_preview import visible_pose, report, HAND_EDGES

# Hold a missing joint for only a very short interval, then hide it.
class MotionFilter:
    def __init__(self, alpha=.65, hold=2):
        if not 0<alpha<=1 or hold<0:
            raise ValueError("Invalid filter settings")
        self.alpha,self.hold=alpha,hold
        self.state={}
    def update(self,points):
        next_state={}
        for i,p in points.items():
            prev=self.state.get(i)
            if prev is not None and prev[1]==0:
                q=tuple(self.alpha*v+(1-self.alpha)*u for v,u in zip(p,prev[0]))
            else:q=p
            next_state[i]=(q,0)
        for i,(p,gap) in self.state.items():
            if i not in points and gap<self.hold:
                next_state[i]=(p,gap+1)
        self.state=next_state
        return {i:p for i,(p,gap) in self.state.items()}


def avatar_frame(cv2,np,pose,hands,w,h):
    canvas=np.full((h,w,3),(22,25,33),dtype=np.uint8)
    def px(p): return (round(p[0]*(w-1)),round(p[1]*(h-1)))
    def distance(a,b):
        x,y=px(pose[a]);u,v=px(pose[b])
        return math.hypot(x-u,y-v)
    scale=max(12.,w*.10)
    if 11 in pose and 12 in pose:
        scale=max(12.,min(w*.35,distance(11,12)))
    outline=(25,28,38)
    shirt=(157,91,54)
    shirtlight=(218,155,84)
    pants=(99,70,58)
    skin=(157,204,239)
    def disk(p,r,c):
        cv2.circle(canvas,px(p),max(1,round(r)),c,-1,cv2.LINE_AA)
    def limb(a,b,thick,c):
        if a not in pose or b not in pose:return
        a,b=pose[a],pose[b]
        radius=max(3,round(thick/2))
        cv2.line(canvas,px(a),px(b),outline,round(thick)+4,cv2.LINE_AA)
        disk(a,radius+2,outline);disk(b,radius+2,outline)
        cv2.line(canvas,px(a),px(b),c,round(thick),cv2.LINE_AA)
        disk(a,radius,c);disk(b,radius,c)
    # Back-to-front ordering: legs, torso, arms, head and fingers.
    for a,b in ((23,25),(24,26),(25,27),(26,28)):
        limb(a,b,max(5,scale*.23),pants)
    for a,b in ((27,31),(28,32)):
        limb(a,b,max(5,scale*.16),shirtlight)
    if all(i in pose for i in (11,12,23,24)):
        poly=np.array([px(pose[i]) for i in (11,12,24,23)],dtype=np.int32)
        cv2.fillConvexPoly(canvas,poly,shirt,cv2.LINE_AA)
        cv2.polylines(canvas,[poly],True,outline,3,cv2.LINE_AA)
        cv2.line(canvas,px(pose[11]),px(pose[12]),shirtlight,3,cv2.LINE_AA)
    elif 11 in pose and 12 in pose:
        limb(11,12,max(8,scale*.17),shirt)
    for a,b in ((11,13),(12,14)):
        limb(a,b,max(5,scale*.19),shirt)
    for a,b in ((13,15),(14,16)):
        limb(a,b,max(4,scale*.14),skin)
    if 0 in pose:
        center=px(pose[0])
        # Head sizing can use ears when both are tracked; otherwise shoulder width.
        head=max(7,scale*.18)
        if 7 in pose and 8 in pose:head=max(7,min(scale*.4,distance(7,8)*.62))
        cv2.ellipse(canvas,center,(round(head),round(head*1.22)),0,0,360,outline,-1,cv2.LINE_AA)
        cv2.ellipse(canvas,center,(max(2,round(head)-2),max(2,round(head*1.22)-2)),0,0,360,skin,-1,cv2.LINE_AA)
        for eye in (2,5):
            if eye in pose:disk(pose[eye],max(1,head*.10),outline)
        if 9 in pose and 10 in pose:
            cv2.line(canvas,px(pose[9]),px(pose[10]),outline,max(1,round(head*.09)),cv2.LINE_AA)
    for hand in hands:
        points={i:(p[0],p[1]) for i,p in enumerate(hand) if len(p)>=2 and all(math.isfinite(x) and 0<=x<=1 for x in p[:2])}
        if all(i in points for i in (0,5,9,13,17)):
            poly=np.array([px(points[i]) for i in (0,5,9,13,17)],np.int32)
            cv2.fillConvexPoly(canvas,poly,skin,cv2.LINE_AA)
        for a,b in HAND_EDGES:
            if a in points and b in points:
                cv2.line(canvas,px(points[a]),px(points[b]),skin,max(2,round(scale*.035)),cv2.LINE_AA)
        for p in points.values():disk(p,max(1,scale*.018),skin)
    return canvas


def render(video,motion,output):
    import cv2
    import numpy as np
    video,motion,output=map(Path,(video,motion,output))
    if output.exists():raise FileExistsError(output)
    data=json.loads(motion.read_text())
    result=report(data)
    frames=data["frames"]
    cap=cv2.VideoCapture(str(video))
    writer=None
    try:
        if not cap.isOpened():raise RuntimeError("Cannot open video")
        w,h,fps=int(cap.get(3)),int(cap.get(4)),cap.get(5)
        if min(w,h)<=0 or not math.isfinite(fps) or fps<=0 or abs(fps-result["fps"])>max(.05,fps*.005):
            raise ValueError("Video FPS/dimensions mismatch")
        height=480
        width=max(2,round(w*height/h/2)*2)
        output.parent.mkdir(parents=True,exist_ok=True)
        filt=MotionFilter(hold=max(0,min(2,round(fps*.12))))
        with tempfile.TemporaryDirectory(dir=output.parent) as folder:
            raw=Path(folder)/"raw.mp4";final=Path(folder)/"final.mp4"
            writer=cv2.VideoWriter(str(raw),cv2.VideoWriter_fourcc(*"mp4v"),fps,(2*width,height))
            if not writer.isOpened():raise RuntimeError("Cannot open writer")
            i=0
            while True:
                ok,im=cap.read()
                if not ok:break
                if i>=len(frames):raise ValueError("Video longer than motion data")
                f=frames[i]
                pose=filt.update(visible_pose(f))
                avatar=avatar_frame(cv2,np,pose,f.get("hands",[]),width,height)
                writer.write(np.hstack((cv2.resize(im,(width,height)),avatar)))
                i+=1
            writer.release();writer=None
            if i!=len(frames):raise ValueError("Video/frame mismatch")
            subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",str(raw),"-c:v","libx264","-pix_fmt","yuv420p","-an","-movflags","+faststart",str(final)],check=True)
            if not final.is_file() or not final.stat().st_size:raise RuntimeError("No output")
            if output.exists():raise FileExistsError(output)
            os.replace(final,output)
        return {**result,"output":str(output),"mode":"2D procedural avatar, not photorealistic"}
    finally:
        cap.release()
        if writer is not None:writer.release()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("video");p.add_argument("motion");p.add_argument("output")
    a=p.parse_args()
    print(json.dumps(render(a.video,a.motion,a.output),indent=2))
