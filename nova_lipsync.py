"""Run an explicitly configured local lip-sync workflow; no bundled model."""
from pathlib import Path
from tempfile import TemporaryDirectory
from nova_video_workflow import bind_workflow
from nova_spoken_film import duration

def synchronize(engine,template,bindings,defaults,video,audio,output,upload_media,ffprobe="ffprobe"):
    video,audio,output=map(Path,(video,audio,output))
    if not video.is_file() or not audio.is_file(): raise ValueError("Missing source media")
    if output.suffix.lower()!=".mp4": raise ValueError("MP4 output required")
    if output.resolve() in (video.resolve(),audio.resolve()): raise ValueError("Output must differ from input")
    seconds=duration(video,ffprobe)
    if duration(audio,ffprobe)>seconds+0.05: raise ValueError("Audio exceeds video duration")
    values=dict(defaults)
    values["video"]=upload_media(video)
    values["audio"]=upload_media(audio)
    workflow=bind_workflow(template,bindings,values)
    output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as folder:
        result=engine.generate(workflow,Path(folder)/"synced.mp4")
        if abs(duration(result,ffprobe)-seconds)>0.1: raise ValueError("Lip sync changed scene duration")
        Path(result).replace(output)
    return output
