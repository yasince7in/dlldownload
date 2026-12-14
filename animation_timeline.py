"""Engine-neutral animation timeline with interpolated character positions."""
import math

def compile_track(keys, fps=30):
    if type(fps) is not int or not 1<=fps<=60:
        raise ValueError("Invalid frame rate")
    if not isinstance(keys,list) or not 1<=len(keys)<=1000:
        raise ValueError("Invalid keyframes")
    points=[]
    for key in keys:
        t=key["time"]
        pos=key["position"]
        if type(t) not in (int,float) or not math.isfinite(t) or not 0<=t<=600:
            raise ValueError("Invalid time")
        if not isinstance(pos,list) or len(pos)!=3 or any(type(x) not in (int,float) or not math.isfinite(x) or abs(x)>10000 for x in pos):
            raise ValueError("Invalid position")
        frame=round(t*fps)
        if points and frame<=points[-1][0]: raise ValueError("Keyframes must increase")
        points.append((frame,pos))
    if points[0][0]!=0: raise ValueError("Track must start at zero")
    result=[]
    j=0
    for frame in range(points[-1][0]+1):
        while j+1<len(points) and frame>=points[j+1][0]: j+=1
        a,p=points[j]
        if j+1<len(points):
            b,q=points[j+1]
            u=(frame-a)/(b-a)
            pos=[x+(y-x)*u for x,y in zip(p,q)]
        else: pos=list(p)
        result.append({"frame":frame,"position":pos})
    return result
