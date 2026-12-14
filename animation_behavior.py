"""Generate reproducible blink and breathing tracks for authored shapes."""
import math
import random

def idle_tracks(actor,blink,breath,duration,seed=42,fps=30):
    if type(fps) is not int or not 24<=fps<=60: raise ValueError("Invalid fps")
    if type(duration) not in (int,float) or not math.isfinite(duration) or not 1<=duration<=600:
        raise ValueError("Invalid duration")
    if not all(isinstance(x,str) and x.strip() for x in (actor,blink,breath)) or blink==breath:
        raise ValueError("Invalid shape names")
    rng=random.Random(seed)
    end=round(duration*fps)
    keys={0:0,end:0}
    frame=round(rng.uniform(1,3)*fps)
    while frame+round(.2*fps)<end:
        keys[frame]=0
        keys[frame+max(1,round(.08*fps))]=1
        keys[frame+round(.2*fps)]=0
        frame+=round(rng.uniform(2.5,6)*fps)
    period=rng.uniform(3.5,5.5)
    step=max(1,round(fps/4))
    samples=sorted(set(range(0,end,step))|{end})
    breathing={f:.12+.1*math.sin(2*math.pi*f/fps/period) for f in samples}
    return [{"object":actor,"shape":shape,"keys":[{"time":f/fps,"value":v} for f,v in sorted(data.items())]} for shape,data in ((blink,keys),(breath,breathing))]
