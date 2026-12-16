"""LivePortrait adapter for the isolated Colab runtime."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

def animate(source, driving, output, root="/content/LivePortrait",
            python="/content/nova-portrait-env/bin/python"):
    source, driving, output = (Path(p).resolve() for p in (source, driving, output))
    root = Path(root).resolve()
    for p in (source, driving, root/"inference.py", Path(python)):
        if not p.is_file():
            raise FileNotFoundError(p)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="nova-portrait-", dir=output.parent) as tmp:
        subprocess.run([python, "-u", str(root/"inference.py"), "-s", str(source),
                        "-d", str(driving), "-o", tmp], cwd=root,
                       env={**os.environ,"MPLBACKEND":"Agg"}, check=True, timeout=1800)
        candidates = [p for p in Path(tmp).glob("*.mp4") if not p.stem.endswith("_concat")]
        if len(candidates) != 1:
            raise RuntimeError("Expected one animation output, found: "+str(candidates))
        probe = subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
                                         "-show_entries","stream=width,height","-of","csv=p=0",
                                         str(candidates[0])],text=True).strip()
        if not probe or not candidates[0].stat().st_size:
            raise RuntimeError("Invalid animation output")
        os.replace(candidates[0], output)
    return output

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("driving")
    p.add_argument("output")
    a=p.parse_args()
    print(animate(a.source,a.driving,a.output))
