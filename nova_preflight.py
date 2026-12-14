"""Read-only first-run diagnostics; no automatic installation."""
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path

def system_ram():
    import os
    try:
        if platform.system()=="Windows":
            import ctypes
            class Memory(ctypes.Structure):
                _fields_=[("length",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(name,ctypes.c_ulonglong) for name in ("total","available","page_total","page_available","virtual_total","virtual_available","extended")]
            info=Memory()
            info.length=ctypes.sizeof(info)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(info)):
                return int(info.total)
        elif hasattr(os,"sysconf"):
            pages=os.sysconf("SC_PHYS_PAGES")
            size=os.sysconf("SC_PAGE_SIZE")
            if pages>0 and size>0:return pages*size
    except (OSError,ValueError,AttributeError):
        pass
    return None

def recommend(gpus):
    from nova_gpu_manager import candidates
    if not gpus:
        return {"status":"unknown","profiles":[],"reason":"No NVIDIA GPU detected"}
    profiles=candidates(gpus)
    return {"status":"estimated","profiles":[{"width":w,"height":h} for w,h in profiles],"requires_render_test":True}

def inspect(root=None):
    root=Path(root or Path.home()).resolve()
    while not root.exists():root=root.parent
    tools={name:bool(shutil.which(name)) for name in ("ffmpeg","ollama","piper","blender","nvidia-smi")}
    gpus=[]
    error=None
    driver=None
    versions=set()
    if tools["nvidia-smi"]:
        try:
            result=subprocess.run(["nvidia-smi","--query-gpu=name,memory.total,memory.free,driver_version","--format=csv,noheader,nounits"],capture_output=True,text=True,timeout=10,check=True)
            for line in result.stdout.splitlines():
                name,total,free,version=line.rsplit(",",3)
                versions.add(version.strip())
                gpus.append({"name":name.strip(),"total_mib":int(total),"free_mib":int(free)})
            if len(versions)==1:driver=next(iter(versions))
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            gpus=[]
            error=type(exc).__name__
    from nova_hardware_fingerprint import fingerprint
    ram=system_ram()
    return {"hardware_fingerprint":fingerprint(gpus,driver,ram),"gpu_driver_version":driver,"ram_total_bytes":ram,"platform":platform.system(),"python":platform.python_version(),"python_supported":sys.version_info>=(3,10),"disk_free_bytes":shutil.disk_usage(root).free,"tools":tools,"nvidia_gpus":gpus,"production_recommendation":recommend(gpus),"gpu_probe_error":error}

if __name__=="__main__":
    print(json.dumps(inspect(),ensure_ascii=False,indent=2))
