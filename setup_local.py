"""Install selected local AI dependencies into an isolated environment."""
import argparse
import subprocess
import sys
import venv
from pathlib import Path

GROUPS={
    "speech":["faster-whisper"],
    "face":["opencv-python-headless"],
    "speaker":["torch","torchaudio","speechbrain"],
    "voice":["piper-tts"],
    "xtts":["coqui-tts","soundfile","torch","torchaudio"],
}
def install(root,groups,runner=subprocess.run):
    if not groups or any(g not in GROUPS for g in groups):
        raise ValueError("Select known dependency groups")
    root=Path(root).resolve()
    if not (root/"pyvenv.cfg").is_file():
        venv.EnvBuilder(with_pip=True).create(root)
    python=root/("Scripts/python.exe" if sys.platform=="win32" else "bin/python")
    packages=list(dict.fromkeys(p for g in groups for p in GROUPS[g]))
    runner([str(python),"-m","pip","install",*packages],check=True,timeout=7200)
    return python

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("groups",nargs="+",choices=list(GROUPS))
    p.add_argument("--env",type=Path,default=Path(".venv"))
    a=p.parse_args()
    print("This downloads third-party packages. Model weights are not included.")
    print("Studio Python:",install(a.env,a.groups))
