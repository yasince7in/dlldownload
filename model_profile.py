"""Advisory profiles, not guarantees of model compatibility."""
import shutil
from hardware import inspect_hardware

def recommend(hardware, free_disk):
    ram=hardware.get("ram_bytes")
    gpu=max((g.get("free_mib",0) for g in hardware.get("gpus",[])),default=0)
    gib=1024**3
    if gpu>=24000 and ram is not None and ram>=32*gib and free_disk>=100*gib:
        profile="high"
    elif gpu>=12000 and ram is not None and ram>=16*gib and free_disk>=50*gib:
        profile="balanced"
    elif gpu>=6000 and ram is not None and ram>=16*gib and free_disk>=30*gib:
        profile="low"
    else:
        profile="planning"
    return {"profile":profile,"free_vram_mib":gpu,"free_disk_bytes":free_disk,
            "concurrent_renders":1,"video_model_verified":False,
            "suggested_preview_height":{"high":720,"balanced":480,"low":360,"planning":None}[profile],
            "note":"Advisory only; actual model requirements and runtime tests determine compatibility."}

def local_profile(root):
    return recommend(inspect_hardware(),shutil.disk_usage(root).free)
