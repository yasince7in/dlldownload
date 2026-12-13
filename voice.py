"""Synthesize speech with an installed Piper executable and local voice model."""
import argparse
import shutil
import subprocess
from pathlib import Path

def synthesize(text, model, output):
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
    subprocess.run([executable, "--model", str(model), "--output_file", str(output)],
                   input=text.encode("utf-8"), check=True, timeout=300)
    return output

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--text", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    print(synthesize(a.text, a.model, a.output))
