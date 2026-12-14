import argparse
import subprocess
import tempfile
import os
from pathlib import Path

def render(output,quality="preview",blender="blender",ffmpeg="ffmpeg",alpha=False):
    if quality not in ("preview","cinema"):raise ValueError("Unknown quality")
    output=Path(output).resolve()
    if output.suffix.lower()!=(".mov" if alpha else ".mp4"):raise ValueError("MOV required for alpha, MP4 otherwise")
    output.parent.mkdir(parents=True,exist_ok=True)
    work=Path(tempfile.mkdtemp(prefix="nova-fire-",dir=output.parent))
    script=Path(__file__).with_name("nova_fire_cinema.py")
    with (work/"render.log").open("w") as log:
        subprocess.run([blender,"-b","--python-exit-code","1","--python",str(script),"--",str(work),quality]+(["--alpha"] if alpha else []),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=21600)
    for i in range(1,73):
        frame=work/f"frame_{i:04d}.png"
        if not frame.is_file():raise RuntimeError(f"Missing frame {i}; see {work}")
        with frame.open("rb") as f:
            if f.read(8)!=bytes.fromhex("89504e470d0a1a0a"):raise RuntimeError(f"Invalid PNG {i}")
    if alpha:
        from nova_alpha_export import export
        export(work,output,ffmpeg)
        return output,work
    tmp=work/"encoded.mp4"
    subprocess.run([ffmpeg,"-nostdin","-y","-v","error","-framerate","24","-start_number","1","-i",str(work/"frame_%04d.png"),"-frames:v","72","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-movflags","+faststart",str(tmp)],check=True,timeout=600)
    os.replace(tmp,output)
    return output,work

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output");p.add_argument("--quality",choices=["preview","cinema"],default="preview");p.add_argument("--blender",default="blender");p.add_argument("--ffmpeg",default="ffmpeg");p.add_argument("--alpha",action="store_true");a=p.parse_args()
    print(render(a.output,a.quality,a.blender,a.ffmpeg,a.alpha))
