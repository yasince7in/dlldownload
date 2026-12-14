"""Sequential AI video generation using the preceding clip's final decoded frame."""
import subprocess
from pathlib import Path
from nova_video_workflow import bind_workflow
from nova_ai_video import VideoEngine

def final_frame(video,output,ffmpeg="ffmpeg"):
    video,output=Path(video),Path(output)
    if not video.is_file() or output.suffix.lower()!=".png": raise ValueError("Invalid video or frame path")
    output.parent.mkdir(parents=True,exist_ok=True)
    temp=output.with_name(output.stem+".part.png")
    try:
        subprocess.run([ffmpeg,"-nostdin","-v","error","-y","-i",str(video),"-map","0:v:0","-an","-fps_mode","passthrough","-update","1",str(temp)],check=True,timeout=600)
        if not temp.is_file() or temp.stat().st_size<8: raise RuntimeError("No decoded frame")
        temp.replace(output)
        return output
    finally: temp.unlink(missing_ok=True)

def chain(scenes,folder,upload_reference,engine=None):
    if not 1<=len(scenes)<=100: raise ValueError("Invalid scene count")
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    engine=engine or VideoEngine()
    previous=None
    results=[]
    for i,scene in enumerate(scenes,1):
        values=dict(scene["values"])
        if previous is not None:
            values["reference"]=upload_reference(previous)
        workflow=bind_workflow(scene["workflow"],scene["bindings"],values)
        video=engine.generate(workflow,folder/f"scene-{i:03}.mp4")
        previous=final_frame(video,folder/f"scene-{i:03}-last.png")
        results.append({"video":str(video),"last_frame":str(previous)})
    return results
