"""Hardware readiness report; never claims a model is installed from VRAM alone."""
import subprocess
import shutil
from nova_ai_video import VideoEngine

def detect(run=subprocess.run):
    try:
        result=run(["nvidia-smi","--query-gpu=name,memory.total,memory.free","--format=csv,noheader,nounits"],capture_output=True,text=True,timeout=10,check=True)
        devices=[]
        for line in result.stdout.splitlines():
            name,total,free=line.rsplit(",",2)
            total,free=int(total),int(free)
            if not 0<=free<=total: raise ValueError("Invalid GPU memory")
            devices.append({"name":name.strip(),"total_mib":total,"free_mib":free})
        return devices
    except (OSError,subprocess.SubprocessError,ValueError):
        return []

def readiness(engine=None,devices=None):
    devices=detect() if devices is None else devices
    free=max((d["free_mib"] for d in devices),default=0)
    tier="high" if free>=24000 else "medium" if free>=12000 else "limited" if free>=6000 else "unverified"
    report={"gpus":devices,"memory_tier":tier,"ffmpeg":bool(shutil.which("ffmpeg")),"comfyui":False,"nodes":[],"model_ready":False}
    try:
        nodes=(engine or VideoEngine()).capabilities()
        report.update(comfyui=True,nodes=sorted(nodes))
    except (OSError,ValueError,RuntimeError) as exc:
        report["connection_error"]=str(exc)
    return report

if __name__=="__main__":
    import json
    print(json.dumps(readiness(),indent=2))
