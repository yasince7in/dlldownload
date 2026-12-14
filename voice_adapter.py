"""Adapter contract for locally installed expressive speech engines."""
import math
import os
import subprocess
import tempfile
import wave
from pathlib import Path

def synthesize_expressive(text, reference, engine, output, emotion="neutral", pace=1.0):
    if not isinstance(text,str) or not text.strip() or len(text)>16000:
        raise ValueError("Invalid dialogue")
    if emotion not in ("neutral","sad","calm","comic","excited","angry"):
        raise ValueError("Invalid emotion")
    if not math.isfinite(pace) or not 0.7<=pace<=1.4:
        raise ValueError("Invalid pace")
    engine=Path(engine).resolve(strict=True)
    reference=Path(reference).resolve(strict=True)
    output=Path(output)
    if output.suffix.lower()!=".wav": raise ValueError("Expected WAV")
    if output.exists(): raise FileExistsError(output)
    with tempfile.TemporaryDirectory(dir=output.parent) as d:
        stage=Path(d)/"speech.wav"
        subprocess.run([str(engine),"--reference",str(reference),"--emotion",emotion,"--pace",str(pace),"--output",str(stage)],input=text.encode("utf-8"),check=True,timeout=600)
        with wave.open(str(stage),"rb") as w:
            if w.getnframes()==0 or w.getframerate()<8000:
                raise ValueError("Invalid speech output")
        os.link(stage,output)
    return output
