"""Detect candidate foot plants from world-space samples on level ground."""
import math

def detect(samples, fps=30, ground=0.0, height_tolerance=0.04,
           speed_tolerance=0.12, min_frames=3):
    if type(fps) is not int or not 1<=fps<=60:
        raise ValueError("Invalid fps")
    if type(min_frames) is not int or min_frames<2:
        raise ValueError("Invalid minimum contact length")
    if not all(math.isfinite(v) for v in (ground,height_tolerance,speed_tolerance)) or min(height_tolerance,speed_tolerance)<0:
        raise ValueError("Invalid ground calibration")
    points=[tuple(p) for p in samples]
    if any(len(p)!=3 or not all(math.isfinite(v) for v in p) for p in points):
        raise ValueError("Invalid foot samples")
    contacts=[]
    start=None
    def emit(a,b):
        if b-a+1>=min_frames:
            p=points[a]
            contacts.append({"start":a/fps,"end":b/fps,"position":[p[0],p[1],ground]})
    for i,p in enumerate(points):
        near=abs(p[2]-ground)<=height_tolerance
        if not near:
            if start is not None: emit(start,i-1)
            start=None
            continue
        if start is None:
            start=i
        elif math.dist(p,points[i-1])*fps>speed_tolerance:
            emit(start,i-1)
            start=i
    if start is not None: emit(start,len(points)-1)
    return contacts
