import subprocess, tempfile, os, math
from pathlib import Path

def composite(base, overlay, output, *, x=0, y=0, width=640, start=0, opacity=1, ffmpeg="ffmpeg"):
    base,overlay,output=map(Path,(base,overlay,output))
    if not base.is_file() or not overlay.is_file() or output.resolve() in (base.resolve(),overlay.resolve()) or output.suffix.lower()!=".mp4":
        raise ValueError("Invalid media paths")
    if any(type(v) is not int for v in (x,y,width)) or not 2<=width<=4096 or width%2 or abs(x)>8192 or abs(y)>8192:
        raise ValueError("Invalid placement")
    if not math.isfinite(start) or not math.isfinite(opacity) or not 0<=start<=3600 or not 0<=opacity<=1:
        raise ValueError("Invalid timing or opacity")
    output.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(suffix=".mp4",dir=output.parent);os.close(fd)
    graph=(f"[0:v]setpts=PTS-STARTPTS[base];"
           f"[1:v]setpts=PTS-STARTPTS+{start:.6f}/TB,scale={width}:-2,format=rgba,colorchannelmixer=aa={opacity:.6f}[fx];"
           f"[base][fx]overlay=x={x}:y={y}:eof_action=pass:repeatlast=0:enable='gte(t,{start:.6f})'[out]")
    try:
        subprocess.run([ffmpeg,"-nostdin","-y","-v","error","-filter_complex_threads","1","-i",str(base),"-i",str(overlay),"-filter_complex",graph,"-map","[out]","-map","0:a?","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",tmp],check=True,timeout=1800)
        os.replace(tmp,output)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return output
