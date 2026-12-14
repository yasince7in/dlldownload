import subprocess
import tempfile
import os
from pathlib import Path

PRESETS={
    "cinematic":"eq=contrast=1.12:saturation=0.85:brightness=-0.025,vignette=PI/5",
    "warm":"colorbalance=rs=0.06:gs=0.02:bs=-0.06,eq=saturation=1.08",
    "cold":"colorbalance=rs=-0.05:bs=0.07,eq=saturation=0.85",
    "noir":"hue=s=0,eq=contrast=1.25,vignette=PI/5",
    "grain":"noise=alls=8:allf=t+u",
    "soft":"gblur=sigma=0.6",
}
def render(source,output,presets,ffmpeg="ffmpeg"):
    source,output=Path(source),Path(output)
    if not source.is_file() or source.resolve()==output.resolve() or output.suffix.lower()!=".mp4":
        raise ValueError("Invalid input/output")
    if not 1<=len(presets)<=6 or any(p not in PRESETS for p in presets):
        raise ValueError("Invalid effect selection")
    output.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(suffix=".mp4",dir=output.parent)
    os.close(fd)
    try:
        subprocess.run([ffmpeg,"-nostdin","-y","-v","error","-i",str(source),"-map","0:v:0","-map","0:a?","-vf",",".join(PRESETS[p] for p in presets),"-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-c:a","aac","-movflags","+faststart",tmp],check=True,timeout=1800)
        os.replace(tmp,output)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return output
