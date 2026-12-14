"""Mix local dialogue and ambience files into a rendered MP4."""
import math
import subprocess
from pathlib import Path

def mux(video, output, tracks, duration, ffmpeg="ffmpeg"):
    video=Path(video).resolve(strict=True)
    output=Path(output).resolve()
    if output.exists() or output.suffix.lower()!=".mp4":
        raise ValueError("Expected new MP4 output")
    if not math.isfinite(duration) or not 0<duration<=600 or not 1<=len(tracks)<=64:
        raise ValueError("Invalid audio timeline")
    cmd=[ffmpeg,"-nostdin","-v","error","-n","-i",str(video)]
    filters=[]
    for i,track in enumerate(tracks,1):
        path=Path(track["file"]).resolve(strict=True)
        start=track.get("start",0)
        gain=track.get("gain",1)
        if not math.isfinite(start) or not 0<=start<duration or not math.isfinite(gain) or not 0<=gain<=4:
            raise ValueError("Invalid audio cue")
        cmd.extend(["-i",str(path)])
        delay=round(start*1000)
        filters.append(f"[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo,volume={gain},adelay={delay}:all=1[a{i}]")
    labels="".join(f"[a{i}]" for i in range(1,len(tracks)+1))
    filters.append(f"{labels}amix=inputs={len(tracks)}:normalize=0,alimiter=limit=0.95,apad,atrim=duration={duration}[mix]")
    cmd.extend(["-filter_complex",";".join(filters),"-map","0:v:0","-map","[mix]","-c:v","copy","-c:a","aac","-b:a","192k","-t",str(duration),"-movflags","+faststart",str(output)])
    subprocess.run(cmd,check=True,timeout=900)
    return output
