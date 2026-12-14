"""Adapt root positions to sampled terrain; not a balance or stair solver."""
import math

def adapt_track(track, query, clearance=0.0, max_slope=35.0, max_step=0.3, spacing=0.1):
    if not all(math.isfinite(v) for v in (clearance,max_slope,max_step,spacing)) or not 0<=max_slope<90 or max_step<=0 or spacing<=0:
        raise ValueError("Invalid terrain limits")
    keys=track["keys"]
    result=[]
    previous=None
    def emit(key):
        nonlocal previous
        x,y,z=key["position"]
        hit=query(x,y)
        if hit is None or not 0<=hit["slope"]<=max_slope:
            raise ValueError("Missing or steep terrain")
        height=hit["position"][2]+clearance
        if not math.isfinite(height) or previous is not None and abs(height-previous)>max_step:
            raise ValueError("Unsafe height transition")
        previous=height
        result.append(dict(key,position=[x,y,height]))
    if not keys:
        raise ValueError("Empty motion track")
    emit(keys[0])
    for a,b in zip(keys,keys[1:]):
        n=max(1,math.ceil(math.dist(a["position"][:2],b["position"][:2])/spacing))
        if len(result)+n>36000:
            raise ValueError("Terrain sample limit exceeded")
        for i in range(1,n+1):
            t=i/n
            key=dict(b,time=a["time"]+(b["time"]-a["time"])*t,
                     position=[u+(v-u)*t for u,v in zip(a["position"],b["position"])])
            if "rotation" in a and "rotation" in b:
                key["rotation"]=[u+(v-u)*t for u,v in zip(a["rotation"],b["rotation"])]
            emit(key)
    return dict(track,keys=result)
