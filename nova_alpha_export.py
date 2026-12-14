import subprocess, tempfile, os
from pathlib import Path

def export(frames, output, ffmpeg="ffmpeg"):
    frames,output=Path(frames),Path(output)
    if output.suffix.lower()!=".mov":raise ValueError("MOV required")
    for i in range(1,73):
        with (frames/f"frame_{i:04d}.png").open("rb") as f:
            header=f.read(26)
        if len(header)!=26 or header[:8]!=bytes.fromhex("89504e470d0a1a0a") or header[25]!=6:
            raise ValueError(f"Frame {i} must be RGBA PNG")
    output.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(suffix=".mov",dir=output.parent);os.close(fd)
    try:
        subprocess.run([ffmpeg,"-nostdin","-y","-v","error","-framerate","24","-start_number","1","-i",str(frames/"frame_%04d.png"),"-frames:v","72","-c:v","prores_ks","-profile:v","4","-pix_fmt","yuva444p10le","-alpha_bits","16",tmp],check=True,timeout=600)
        os.replace(tmp,output)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return output
