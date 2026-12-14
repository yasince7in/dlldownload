"""Mix sequential dialogue into a single PCM soundtrack with exact pauses."""
import wave
import tempfile
import os
from pathlib import Path

def render_dialogue(plan,output):
    output=Path(output)
    if output.exists(): raise FileExistsError(output)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage=Path(tmp)/"dialogue.wav"
        with wave.open(str(stage),"wb") as dst:
            cursor=0
            fmt=None
            for turn in plan["turns"]:
                with wave.open(turn["audio"],"rb") as src:
                    current=(src.getnchannels(),src.getsampwidth(),src.getframerate())
                    if fmt is None:
                        fmt=current
                        dst.setparams((*fmt,0,"NONE","not compressed"))
                    if current!=fmt: raise ValueError("Audio formats must match")
                    start=round(turn["start"]*fmt[2])
                    if start<cursor: raise ValueError("Overlapping dialogue")
                    silence=bytes([128 if fmt[1]==1 else 0])*fmt[0]*fmt[1]
                    remaining=start-cursor
                    while remaining:
                        n=min(remaining,8192)
                        dst.writeframesraw(silence*n)
                        remaining-=n
                    while True:
                        data=src.readframes(8192)
                        if not data: break
                        dst.writeframesraw(data)
                    cursor=start+src.getnframes()
            if fmt is None: raise ValueError("Empty dialogue")
        os.link(stage,output)
    return output
