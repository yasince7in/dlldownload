"""Mix operator-provided sound effects at specified timeline positions."""
import math
import os
import subprocess
import tempfile
from pathlib import Path

def _mix_batch(video,effects,output):
    if not isinstance(effects,list) or not 1<=len(effects)<=32:
        raise ValueError("Expected 1 to 32 effects")
    output=Path(output)
    if output.exists(): raise FileExistsError(output)
    args=["ffmpeg","-nostdin","-v","error","-i",str(video)]
    filters=[]
    for i,e in enumerate(effects,1):
        path=Path(e["file"]).resolve(strict=True)
        start=float(e["start"])
        gain=float(e.get("gain",0.2))
        if not math.isfinite(start) or not 0<=start<=86400 or not math.isfinite(gain) or not 0<=gain<=1:
            raise ValueError("Invalid effect timing or gain")
        duration=float(e.get("duration",30))
        if not math.isfinite(duration) or not 0<duration<=3600: raise ValueError("Invalid effect duration")
        args+=["-i",str(path)]
        filters.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={duration},volume={gain},adelay={round(start*1000)}:all=1[e{i}]")
    filters.append("[0:a]aresample=48000,aformat=channel_layouts=stereo[base]")
    filters.append("[base]"+"".join(f"[e{i}]" for i in range(1,len(effects)+1))+f"amix=inputs={len(effects)+1}:duration=first:normalize=0,alimiter=limit=0.95:level=0[a]")
    with tempfile.TemporaryDirectory(dir=output.parent) as d:
        stage=Path(d)/"effects.mp4"
        subprocess.run(args+["-filter_complex",";".join(filters),"-map","0:v:0","-map","[a]","-c:v","copy","-c:a","aac","-shortest",str(stage)],check=True,timeout=7200)
        os.link(stage,output)
    return output


def mix_effects(video,effects,output):
    if not isinstance(effects,list) or not 1<=len(effects)<=320:
        raise ValueError("Expected 1 to 320 effects")
    output=Path(output)
    if output.exists(): raise FileExistsError(output)
    if len(effects)<=32: return _mix_batch(video,effects,output)
    with tempfile.TemporaryDirectory(dir=output.parent) as d:
        current=Path(video)
        for start in range(0,len(effects),32):
            target=Path(d)/f"batch-{start}.mp4"
            _mix_batch(current,effects[start:start+32],target)
            current=target
        os.link(current,output)
    return output
