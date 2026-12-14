"""Run a trusted local Turkish forced-alignment engine and validate its output."""
import json
import math
import subprocess
import wave
from pathlib import Path
from animation_viseme import MAP

def align(audio,text,engine,runner=subprocess.run):
    audio=Path(audio).resolve(strict=True)
    engine=Path(engine).resolve(strict=True)
    if not isinstance(text,str) or not text.strip() or len(text)>16000:
        raise ValueError("Invalid transcript")
    with wave.open(str(audio),"rb") as wav:
        duration=wav.getnframes()/wav.getframerate()
    if not 0<duration<=600: raise ValueError("Invalid audio duration")
    result=runner([str(engine),"--audio",str(audio),"--language","tr"],input=text,encoding="utf-8",capture_output=True,check=True,timeout=600)
    if len(result.stdout)>2000000: raise ValueError("Alignment output too large")
    items=json.loads(result.stdout)
    if not isinstance(items,list) or not 1<=len(items)<=10000: raise ValueError("Invalid alignment")
    last=0
    for item in items:
        a,b,p=item["start"],item["end"],item["phoneme"]
        if any(type(x) not in (int,float) or not math.isfinite(x) for x in (a,b)) or not last<=a<b<=duration:
            raise ValueError("Alignment outside audio timeline")
        if p not in MAP and p not in ("sil","pau"): raise ValueError("Unsupported phoneme")
        last=b
    return items
