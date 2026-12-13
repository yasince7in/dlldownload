import os
import shutil
import subprocess
import platform

def inspect_hardware():
    ram = None
    try:
        ram = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    except (AttributeError, ValueError, OSError):
        pass
    gpus = []
    executable = shutil.which("nvidia-smi")
    if executable:
        try:
            result = subprocess.run([executable,"--query-gpu=name,memory.total,memory.free","--format=csv,noheader,nounits"],capture_output=True,text=True,check=True,timeout=5)
            for line in result.stdout.splitlines():
                name,total,free = line.rsplit(",",2)
                gpus.append({"name":name.strip(),"total_mib":int(total),"free_mib":int(free)})
        except (ValueError,OSError,subprocess.SubprocessError):
            pass
    return {"platform":platform.system(),"cpu_threads":os.cpu_count(),"ram_bytes":ram,"gpus":gpus,
            "recommended_concurrent_renders":1,"cuda_detected":bool(gpus)}
