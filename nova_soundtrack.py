import subprocess
import tempfile
import json
import math
import os
from pathlib import Path

def mix(video,music,output,volume=.22,ffmpeg="ffmpeg",ffprobe="ffprobe"):
    video,music,output=map(Path,(video,music,output))
    if not 0<=volume<=1 or output.suffix.lower()!=".mp4" or output.resolve() in (video.resolve(),music.resolve()):
        raise ValueError("Invalid output or volume")
    meta=json.loads(subprocess.check_output([ffprobe,"-v","error","-show_streams","-show_format","-of","json",str(video)],timeout=30))
    duration=float(meta["format"]["duration"])
    if not math.isfinite(duration) or duration<=0: raise ValueError("Invalid duration")
    dialogue=any(s["codec_type"]=="audio" for s in meta["streams"])
    fade=min(1.5,duration/3)
    filters=f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={duration},asetpts=PTS-STARTPTS,volume={volume},afade=t=in:d={fade},afade=t=out:st={duration-fade}:d={fade}[music]"
    if dialogue:
        filters+=f";[0:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={duration},asplit=2[voice][sc];[music][sc]sidechaincompress=threshold=0.025:ratio=8:attack=15:release=500[duck];[voice][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[out]"
    else:
        filters+=";[music]alimiter=limit=0.95[out]"
    output.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(suffix=".mp4",dir=output.parent)
    os.close(fd)
    try:
        subprocess.run([ffmpeg,"-nostdin","-y","-v","error","-i",str(video),"-stream_loop","-1","-i",str(music),"-filter_complex",filters,"-map","0:v:0","-map","[out]","-c:v","copy","-c:a","aac","-b:a","192k","-t",str(duration),"-movflags","+faststart",tmp],check=True,timeout=1800)
        os.replace(tmp,output)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return output
