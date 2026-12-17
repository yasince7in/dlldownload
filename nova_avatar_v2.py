"""CPU stylized avatar V2: safe framing, shaded segments, depth ordering.
This is a procedural 2.5D preview, not photorealistic or a true 3D rig.
"""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

from nova_body_avatar import MotionFilter
from nova_pose_preview import report, visible_pose, HAND_EDGES


def stage_point(p, width, height):
    # Keep visible even when the driving landmark reaches an image boundary.
    return (.14*width + .72*width*p[0], .15*height + .70*height*p[1])


def hand_points(hand):
    return {i: tuple(p[:2]) for i,p in enumerate(hand)
            if len(p)>=2 and all(math.isfinite(x) and 0<=x<=1 for x in p[:2])}


def mix(color, other, a):
    return tuple(round(x*(1-a)+y*a) for x,y in zip(color,other))


def background(w,h):
    from PIL import Image, ImageDraw
    im=Image.new("RGB",(w,h))
    d=ImageDraw.Draw(im)
    for y in range(h):
        d.line((0,y,w,y), fill=mix((24,41,61),(7,15,27),y/max(1,h-1)))
    d.ellipse((w*.17,h*.85,w*.83,h*.98),fill=(14,25,38))
    d.line((w*.08,h*.93,w*.92,h*.93),fill=(35,54,72),width=1)
    return im


def avatar_frame(base, pose, hands, depths=None):
    from PIL import ImageDraw
    im=base.copy()
    w,h=im.size
    d=ImageDraw.Draw(im)
    depths=depths or {}
    pts={i:stage_point(p,w,h) for i,p in pose.items()}
    scale=math.dist(pts[11],pts[12]) if 11 in pts and 12 in pts else h*.20
    scale=max(h*.065,min(h*.48,scale))
    skin=(221,175,139); jacket=(42,155,170); pants=(62,77,110)
    dark=(13,23,35)
    def ellipse(p,rx,ry,c):
        x,y=p
        d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=c)
    def capsule(a,b,r,c):
        r=max(1,r)
        # Rounded outlines and a highlight following the long axis.
        for rr,col,off in ((r+1.4,dark,0),(r,mix(c,dark,.30),0),
                           (r*.82,c,-r*.06),(r*.45,mix(c,(255,255,255),.24),-r*.23)):
            aa=(a[0]+off,a[1]+off); bb=(b[0]+off,b[1]+off)
            d.line((aa,bb),fill=col,width=max(1,round(rr*2)))
            ellipse(aa,rr,rr,col); ellipse(bb,rr,rr,col)
    def bone(a,b,r,c):
        if a in pts and b in pts: capsule(pts[a],pts[b],r,c)
    def z(ids):
        valid=[depths[i] for i in ids if i in depths]
        return sum(valid)/len(valid) if valid else 0.
    def side(shoulder, elbow, wrist, hip,knee,ankle,heel,toe):
        def arm():
            bone(shoulder,elbow,scale*.12,jacket)
            bone(elbow,wrist,scale*.085,skin)
        def leg():
            bone(hip,knee,scale*.15,pants)
            bone(knee,ankle,scale*.12,pants)
            if heel in pts and toe in pts:
                bone(heel,toe,scale*.10,(116,151,170))
        return ((z((shoulder,elbow,wrist)),arm),(z((hip,knee,ankle)),leg))
    parts=[*side(11,13,15,23,25,27,29,31),*side(12,14,16,24,26,28,30,32)]
    def torso():
        ids=(11,12,24,23)
        if not all(i in pts for i in ids):
            bone(11,12,scale*.12,jacket)
            return
        p=[pts[i] for i in ids]
        d.polygon(p, fill=mix(jacket,dark,.23),outline=dark,width=2)
        center=lambda a,b: ((a[0]+b[0])/2,(a[1]+b[1])/2)
        top=center(p[0],p[1]); bottom=center(p[2],p[3])
        d.polygon([p[0],top,bottom,p[3]],fill=jacket)
        d.line((p[0],top,p[1]),fill=mix(jacket,(255,255,255),.32),width=max(2,round(scale*.035)))
        d.line((top,bottom),fill=(25,91,106),width=max(1,round(scale*.018)))
        capsule(p[2],p[3],scale*.08,pants)
    parts.append((z((11,12,23,24)),torso))
    # Higher MediaPipe relative z is farther from the camera.
    for _,draw in sorted(parts,key=lambda x:x[0],reverse=True): draw()
    if 0 in pts:
        nose=pts[0]
        ears=[pts[i] for i in (7,8) if i in pts]
        head=(sum(p[0] for p in ears)/2,sum(p[1] for p in ears)/2) if len(ears)==2 else nose
        r=math.dist(*ears)*.62 if len(ears)==2 else scale*.22
        r=min(h*.09,max(h*.024,r))
        center=(head[0],head[1]-r*.12)
        if 11 in pts and 12 in pts:
            neck=((pts[11][0]+pts[12][0])/2,(pts[11][1]+pts[12][1])/2)
            capsule((center[0],center[1]+r*.80),neck,r*.32,skin)
        ellipse(center,r+1,r*1.18+1,dark)
        ellipse(center,r,r*1.18,mix(skin,dark,.25))
        ellipse((center[0]-r*.10,center[1]-r*.06),r*.86,r*1.04,skin)
        ellipse((center[0]-r*.24,center[1]-r*.52),r*.58,r*.31,mix(skin,(255,255,255),.17))
        x,y=center
        d.arc((x-r,y-r*1.21,x+r,y+r*.52),180,358,fill=(45,36,39),width=max(2,round(r*.30)))
        for i in (2,5):
            if i in pts and math.dist(pts[i],center)<r:
                ellipse(pts[i],max(1,r*.09),max(1,r*.085),dark)
        if 9 in pts and 10 in pts and all(math.dist(pts[i],center)<r*1.3 for i in (9,10)):
            d.line((pts[9],pts[10]),fill=(103,54,54),width=max(1,round(r*.07)))
    for hand in hands:
        hp={i:stage_point(p,w,h) for i,p in hand.items()}
        if all(i in hp for i in (0,5,9,13,17)):
            d.polygon([hp[i] for i in (0,5,9,13,17)],fill=skin,outline=mix(skin,dark,.30))
        for a,b in HAND_EDGES+((0,1),):
            if a in hp and b in hp: capsule(hp[a],hp[b],max(1,scale*.026),skin)
    return im


def depths_for(frame, pose):
    raw=frame.get("pose") or []
    if not raw:return {}
    return {i:p[2] for i,p in enumerate(raw[0]) if i in pose and len(p)>2 and math.isfinite(p[2])}


def run(video,motion,output):
    from PIL import Image
    video,motion,output=map(Path,(video,motion,output))
    if output.exists():raise FileExistsError(output)
    data=json.loads(motion.read_text())
    quality=report(data); fps=quality["fps"]
    meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,avg_frame_rate","-of","json",str(video)]))["streams"][0]
    from fractions import Fraction
    actual=float(Fraction(meta["avg_frame_rate"]))
    if abs(actual-fps)>max(.05,fps*.005):raise ValueError("Source FPS mismatch")
    h=480; w=max(2,round(meta["width"]*h/meta["height"]/2)*2)
    base=background(w,h)
    output.parent.mkdir(parents=True,exist_ok=True)
    filt=MotionFilter(alpha=.75,hold=min(2,round(fps*.08)))
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        dest=Path(tmp)/"preview.mp4"
        dec=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",str(video),"-map","0:v:0",
            "-an","-vf",f"scale={w}:{h}","-vsync","0","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
        enc=None
        try:
            enc=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
                "-s",f"{2*w}x{h}","-r",str(fps),"-i","-","-an","-threads","2","-c:v","libx264","-preset","fast",
                "-pix_fmt","yuv420p","-movflags","+faststart",str(dest)],stdin=subprocess.PIPE)
            for f in data["frames"]:
                raw=dec.stdout.read(w*h*3)
                if len(raw)!=w*h*3:raise ValueError("Video has fewer frames than motion")
                source=Image.frombytes("RGB",(w,h),raw)
                visible=visible_pose(f)
                pose=filt.update(visible)
                hands=[hand_points(hand) for hand in f.get("hands",[])]
                result=avatar_frame(base,pose,hands,depths_for(f,visible))
                combined=Image.new("RGB",(2*w,h))
                combined.paste(source,(0,0)); combined.paste(result,(w,0))
                enc.stdin.write(combined.tobytes())
            if dec.stdout.read(1):raise ValueError("Video has more frames than motion")
            enc.stdin.close()
            if dec.wait()!=0 or enc.wait()!=0:raise RuntimeError("Video conversion failed")
            if not dest.exists() or not dest.stat().st_size:raise RuntimeError("No output")
            if output.exists():raise FileExistsError(output)
            os.replace(dest,output)
        finally:
            for p in (dec,enc):
                if p is not None:
                    if p.poll() is None:p.kill()
                    p.wait()
                    if p.stdin:p.stdin.close()
                    if p.stdout:p.stdout.close()
    return {**quality,"output":str(output),"mode":"CPU shaded 2.5D preview","audio":False}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("video");p.add_argument("motion");p.add_argument("output")
    a=p.parse_args()
    print(json.dumps(run(a.video,a.motion,a.output),indent=2))
