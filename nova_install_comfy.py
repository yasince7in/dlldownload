"""Install ComfyUI for NVIDIA Windows systems using an explicitly selected revision."""
import argparse
import re
import subprocess
from pathlib import Path
import sys

def install(root,revision,runner=subprocess.run):
    if not re.fullmatch(r"[0-9a-fA-F]{40}",revision):
        raise ValueError("An exact ComfyUI commit SHA is required")
    root=Path(root).resolve()
    def run(args,**kw):
        return runner(args,check=True,timeout=7200,**kw)
    run(["nvidia-smi"])
    if not root.exists():
        run(["git","clone","https://github.com/comfyanonymous/ComfyUI.git",str(root)])
    origin=run(["git","-C",str(root),"remote","get-url","origin"],capture_output=True,text=True).stdout.strip()
    if origin not in ("https://github.com/comfyanonymous/ComfyUI.git","https://github.com/Comfy-Org/ComfyUI.git"):
        raise ValueError("Unexpected ComfyUI repository origin")
    dirty=run(["git","-C",str(root),"status","--porcelain","--untracked-files=no"],capture_output=True,text=True).stdout.strip()
    if dirty:
        raise RuntimeError("ComfyUI has local modifications; installation stopped")
    run(["git","-C",str(root),"fetch","origin",revision])
    run(["git","-C",str(root),"checkout","--detach",revision])
    env=root/".venv"
    python=env/("Scripts/python.exe" if sys.platform=="win32" else "bin/python")
    if not python.is_file():
        run([sys.executable,"-m","venv",str(env)])
    run([str(python),"-m","pip","install","torch","torchvision","torchaudio","--index-url","https://download.pytorch.org/whl/cu128"])
    run([str(python),"-m","pip","install","-r",str(root/"requirements.txt")])
    run([str(python),"-m","pip","check"])
    run([str(python),"-c","import torch; assert torch.cuda.is_available(), 'CUDA unavailable'; print(torch.cuda.get_device_name(0))"])
    return python

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root")
    p.add_argument("--revision",required=True)
    a=p.parse_args()
    print(install(a.root,a.revision))
