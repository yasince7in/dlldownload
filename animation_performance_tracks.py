"""Generate authored facial shape tracks for character performance."""
import hashlib
import math
import random

def plan_performance(character,mesh,cues,duration,fps=24,seed=42,blink="Blink",reaction=None):
    if type(fps) is not int or not 1<=fps<=60 or not math.isfinite(duration) or not 0<duration<=120:
        raise ValueError("Invalid performance timeline")
    rng=random.Random(int.from_bytes(hashlib.sha256(f"{seed}:{character}".encode()).digest()[:8],"big"))
    end=round(duration*fps)
    keys={0:0.0,end:0.0}
    frame=round(rng.uniform(1.5,3.5)*fps)
    while frame+2<end:
        half=max(1,round(.07*fps))
        if frame-half>0 and frame+half<end:
            keys.update({frame-half:0.0,frame:1.0,frame+half:0.0})
        frame+=max(3,round(rng.uniform(2.5,5.5)*fps))
    def track(shape,values):
        return {"object":mesh,"shape":shape,"keys":[{"time":i/fps,"value":v} for i,v in sorted(values.items())]}
    result=[track(blink,keys)]
    if reaction:
        if reaction==blink: raise ValueError("Duplicate facial shape")
        values={0:0.0,end:0.0}
        for cue in cues:
            a,b=cue["start"],cue["end"]
            if not 0<=a<b<=duration: raise ValueError("Invalid cue")
            if cue["character"]==character or b-a<0.7: continue
            first=round(a*fps)
            last=round(b*fps)
            mid=(first+last)//2
            if first<mid<last:
                values.update({first:0.0,mid:rng.uniform(.15,.45),last:0.0})
        result.append(track(reaction,values))
    return result
