"""Amplitude-driven jaw motion; not phoneme recognition."""
import math
import wave
from array import array
import sys

def jaw_track(cues,character,object_name,shape="JawOpen",fps=30):
    if type(fps) is not int or not 1<=fps<=60:
        raise ValueError("Invalid fps")
    values={}
    for cue in cues:
        if cue["character"]!=character: continue
        start=cue["start"]
        if not math.isfinite(start) or not 0<=start<=600:
            raise ValueError("Invalid cue start")
        with wave.open(cue["file"],"rb") as w:
            rate=w.getframerate()
            channels=w.getnchannels()
            count=w.getnframes()
            if w.getsampwidth()!=2 or start+count/rate>600:
                raise ValueError("Expected 16-bit PCM within timeline")
            base=round(start*fps)
            smooth=0.0
            for i in range(math.ceil(count*fps/rate)):
                a=round(i*rate/fps)
                b=min(count,round((i+1)*rate/fps))
                samples=array("h",w.readframes(b-a))
                if sys.byteorder!="little": samples.byteswap()
                rms=math.sqrt(sum(s*s for s in samples)/max(1,len(samples)))/32768
                target=min(1,max(0,(rms-0.012)*5))
                smooth=0.35*smooth+0.65*target
                values[base+i]=max(values.get(base+i,0),smooth)
            values.setdefault(max(0,base-1),0)
            values.setdefault(base+math.ceil(count*fps/rate),0)
    return {"object":object_name,"shape":shape,"keys":[{"time":i/fps,"value":v} for i,v in sorted(values.items())]}
