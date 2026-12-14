"""Mix a user-provided soundtrack under existing video dialogue using FFmpeg."""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

def mix(video, music, output):
    video=Path(video).resolve(strict=True)
    music=Path(music).resolve(strict=True)
    output=Path(output).resolve()
    if output.exists():
        raise FileExistsError(output)
    if output.suffix.lower() != ".mp4":
        raise ValueError("Output must be MP4")
    graph=("[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[voice][side];"
           "[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.18[bed];"
           "[bed][side]sidechaincompress=threshold=0.025:ratio=8:attack=20:release=350[duck];"
           "[voice][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[mix]")
    with tempfile.TemporaryDirectory(dir=output.parent) as d:
        stage=Path(d)/"mixed.mp4"
        subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(video),"-stream_loop","-1","-i",str(music),"-filter_complex",graph,"-map","0:v:0","-map","[mix]","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",str(stage)],check=True,timeout=7200)
        if not stage.is_file() or not stage.stat().st_size:
            raise RuntimeError("Missing mixed output")
        with stage.open("rb") as src, output.open("xb") as dst:
            try:
                shutil.copyfileobj(src,dst)
            except BaseException:
                dst.close()
                output.unlink()
                raise
    return output

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("video","music","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    print(mix(a.video,a.music,a.output))
