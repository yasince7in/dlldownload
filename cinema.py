"""Local final color and resolution finishing."""
import subprocess
import tempfile
from pathlib import Path
import os

def finish(video,output,preset="natural",height=1080):
    filters={"natural":"eq=contrast=1.02:saturation=1.03","warm":"eq=contrast=1.04:saturation=1.08,colorbalance=rs=.025:bs=-.025","cool":"eq=contrast=1.04:saturation=.95,colorbalance=bs=.025:rs=-.025"}
    if preset not in filters or height not in (720,1080,2160):
        raise ValueError("Invalid finishing preset")
    output=Path(output)
    if output.exists(): raise FileExistsError(output)
    with tempfile.TemporaryDirectory(dir=output.parent) as d:
        stage=Path(d)/"final.mp4"
        subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(video),"-vf",filters[preset]+f",scale=-2:{height}:flags=lanczos","-c:v","libx264","-crf","18","-preset","medium","-c:a","aac","-movflags","+faststart",str(stage)],check=True,timeout=14400)
        os.link(stage,output)
    return output
