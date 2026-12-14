"""Local landmark geometry; detector integration is separate."""
import math

def aperture(points):
    if points is None:
        return None
    def distance(a,b):
        p,q=points[a],points[b]
        return math.hypot(p[0]-q[0],p[1]-q[1])
    width=distance(61,291)
    height=distance(13,14)
    if not math.isfinite(width) or not math.isfinite(height) or width<=1e-8:
        return None
    return height/width

def motion_samples(frames,max_gap=0.25):
    if not math.isfinite(max_gap) or max_gap<=0:
        raise ValueError("Invalid gap")
    previous=None
    last=-1
    result=[]
    for t,points in frames:
        if not math.isfinite(t) or t<0 or t<=last:
            raise ValueError("Invalid frame timestamp")
        current=aperture(points)
        motion=None
        if current is not None and previous is not None and t-last<=max_gap:
            motion=abs(current-previous)
        result.append((t,motion))
        previous=current
        last=t
    return result
