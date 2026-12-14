"""Join compatible PCM WAV segments with explicit silence."""
import math
import os
import tempfile
import wave
from pathlib import Path

def join_segments(segments, output):
    if not 1<=len(segments)<=100: raise ValueError("Invalid segment count")
    output=Path(output)
    if output.exists(): raise FileExistsError(output)
    with tempfile.TemporaryDirectory(dir=output.parent) as d:
        stage=Path(d)/"joined.wav"
        fmt=None
        with wave.open(str(stage),"wb") as dest:
            for path,pause in segments:
                if not math.isfinite(pause) or not 0<=pause<=3: raise ValueError("Invalid pause")
                with wave.open(str(path),"rb") as src:
                    current=(src.getnchannels(),src.getsampwidth(),src.getframerate())
                    if fmt is None:
                        fmt=current
                        dest.setnchannels(fmt[0]);dest.setsampwidth(fmt[1]);dest.setframerate(fmt[2])
                    if current!=fmt or src.getnframes()==0: raise ValueError("Incompatible or empty segment")
                    while True:
                        chunk=src.readframes(8192)
                        if not chunk: break
                        dest.writeframesraw(chunk)
                    silence=(b"\x80" if fmt[1]==1 else b"\x00"*fmt[1])*fmt[0]
                    dest.writeframesraw(silence*round(pause*fmt[2]))
        os.link(stage,output)
    return output
