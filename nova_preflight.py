"""Read-only first-run diagnostics; no automatic installation."""
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path

def inspect(root=None):
    root=Path(root or Path.home()).resolve()
    while not root.exists():root=root.parent
    tools={name:bool(shutil.which(name)) for name in ("ffmpeg","ollama","piper","blender","nvidia-smi")}
    gpus=[]
    error=None
    if tools["nvidia-smi"]:
        try:
            result=subprocess.run(["nvidia-smi","--query-gpu=name,memory.total,memory.free","--format=csv,noheader,nounits"],capture_output=True,text=True,timeout=10,check=True)
            for line in result.stdout.splitlines():
                name,total,free=line.rsplit(",",2)
                gpus.append({"name":name.strip(),"total_mib":int(total),"free_mib":int(free)})
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            error=type(exc).__name__
    return {"platform":platform.system(),"python":platform.python_version(),"python_supported":sys.version_info>=(3,10),"disk_free_bytes":shutil.disk_usage(root).free,"tools":tools,"nvidia_gpus":gpus,"gpu_probe_error":error}

if __name__=="__main__":
    print(json.dumps(inspect(),ensure_ascii=False,indent=2))
