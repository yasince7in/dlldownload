"""Generate basic original procedural Foley WAV assets; no model or network."""
import math
import random
import struct
import wave
from pathlib import Path

KINDS=("rain","wind","thunder","phone","footsteps","door")
def synthesize(kind,output,seconds=3,seed=42):
    if kind not in KINDS or not math.isfinite(seconds) or not 0.1<=seconds<=30:
        raise ValueError("Invalid effect or duration")
    rate=24000
    rng=random.Random(seed)
    low=0.0
    frames=bytearray()
    for i in range(round(seconds*rate)):
        t=i/rate
        noise=rng.uniform(-1,1)
        low=0.97*low+0.03*noise
        if kind=="rain": x=0.18*noise+0.25*low
        elif kind=="wind": x=low*(0.6+0.3*math.sin(t*2))
        elif kind=="thunder": x=low*2.5*math.exp(-t*1.4)
        elif kind=="phone": x=0.22*(math.sin(2*math.pi*440*t)+math.sin(2*math.pi*480*t))*(t%2<0.8)
        elif kind=="footsteps": x=(low*2+noise*0.1)*math.exp(-(t%0.55)*28)
        else: x=(low+0.12*math.sin(2*math.pi*130*t))*math.exp(-t*9)
        fade=min(1,t*100,max(0,(seconds-t)*100))
        frames.extend(struct.pack("<h",round(max(-1,min(1,x*fade))*32767)))
    with Path(output).open("xb") as f:
        with wave.open(f,"wb") as w:
            w.setparams((1,2,rate,0,"NONE","not compressed"))
            w.writeframes(frames)
    return Path(output)

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    a=p.parse_args()
    a.directory.mkdir(parents=True,exist_ok=True)
    for kind in KINDS:
        target=a.directory/(kind+".wav")
        if not target.exists(): synthesize(kind,target)
