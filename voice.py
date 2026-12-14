"""Synthesize speech with an installed Piper executable and local voice model."""
import argparse
import math
import os
import tempfile
import wave
import shutil
import subprocess
from pathlib import Path

def synthesize(text, model, output, pace=1.0):
    if not math.isfinite(pace) or not 0.7<=pace<=1.4:
        raise ValueError('Invalid speech pace')
    if not text.strip():
        raise ValueError("Speech text is required")
    executable = shutil.which("piper")
    if not executable:
        raise RuntimeError("Install Piper and a compatible voice model")
    model = Path(model).resolve(strict=True)
    config = Path(str(model) + ".json")
    if model.suffix != ".onnx" or not config.is_file():
        raise ValueError("An ONNX model and matching JSON configuration are required")
    output = Path(output).resolve()
    if output.suffix.lower() != ".wav":
        raise ValueError("Output must be WAV")
    if output.exists():
        raise FileExistsError(output)
    with tempfile.TemporaryDirectory(dir=output.parent) as d:
        stage=Path(d)/"speech.wav"
        args=[executable,"--model",str(model),"--output_file",str(stage)]
        if pace!=1.0: args+=["--length_scale",str(1/pace)]
        subprocess.run(args,input=text.encode("utf-8"),check=True,timeout=300)
        with wave.open(str(stage),"rb") as w:
            if w.getnframes()==0: raise ValueError("Empty speech output")
        os.link(stage,output)
    return output

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--text", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    print(synthesize(a.text, a.model, a.output))
