import json,subprocess,tempfile
from pathlib import Path
from nova_spoken_film import duration

def assemble(clips,output,ffmpeg="ffmpeg",ffprobe="ffprobe"):
    if not clips:raise ValueError("No clips")
    output=Path(output).resolve()
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root=Path(tmp)
        for i,clip in enumerate(clips):
            seconds=duration(clip,ffprobe)
            streams=json.loads(subprocess.check_output([ffprobe,"-v","error","-show_streams","-of","json",str(clip)],timeout=30))["streams"]
            audio=any(s["codec_type"]=="audio" for s in streams)
            cmd=[ffmpeg,"-nostdin","-v","error","-i",str(clip)]
            if not audio:cmd+=["-f","lavfi","-i","anullsrc=r=48000:cl=stereo"]
            cmd+=["-map","0:v:0","-map","0:a:0" if audio else "1:a:0","-vf","scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24,format=yuv420p","-af","aresample=48000,apad","-ac","2","-t",str(seconds),"-c:v","libx264","-crf","19","-c:a","aac",str(root/f"{i}.mp4")]
            subprocess.run(cmd,check=True,timeout=900)
        listing=root/"concat.txt"
        listing.write_text("".join(f"file '{i}.mp4'\n" for i in range(len(clips))),encoding="utf-8")
        final=root/"final.mp4"
        subprocess.run([ffmpeg,"-nostdin","-v","error","-f","concat","-safe","1","-i",str(listing),"-c","copy","-movflags","+faststart",str(final)],check=True,timeout=900)
        final.replace(output)
    return output
