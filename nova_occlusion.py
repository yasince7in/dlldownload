import os
import subprocess
import tempfile
from pathlib import Path

def composite_behind(original, effected, mask, output, ffmpeg="ffmpeg"):
    """White mask preserves original foreground; black reveals effected scene.
    Inputs must be synchronized, full-frame videos of equal dimensions and duration.
    """
    original,effected,mask,output=map(Path,(original,effected,mask,output))
    if not all(p.is_file() for p in (original,effected,mask)):
        raise ValueError("Missing input")
    if output.suffix.lower()!=".mp4" or output.resolve() in [p.resolve() for p in (original,effected,mask)]:
        raise ValueError("Invalid output")
    output.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(suffix=".mp4",dir=output.parent);os.close(fd)
    # Use RGB planes so a grayscale mask controls every color channel equally.
    graph="[0:v]setpts=PTS-STARTPTS,format=gbrp[fg];[1:v]setpts=PTS-STARTPTS,format=gbrp[bg];[2:v]setpts=PTS-STARTPTS,format=gray,format=gbrp[m];[bg][fg][m]maskedmerge=planes=7[out]"
    try:
        subprocess.run([ffmpeg,"-nostdin","-y","-v","error","-filter_complex_threads","1","-i",str(original),"-i",str(effected),"-i",str(mask),"-filter_complex",graph,"-map","[out]","-map","0:a?","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-movflags","+faststart",tmp],check=True,timeout=1800)
        os.replace(tmp,output)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return output
