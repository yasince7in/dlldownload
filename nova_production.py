"""Local production pipeline using explicitly supplied ComfyUI API workflows."""
import argparse
import json
import subprocess
import uuid
from pathlib import Path
from urllib.request import Request,urlopen
from nova_ai_video import VideoEngine
from nova_scene_continuity import chain

def upload_reference(engine,path):
    path=Path(path)
    data=path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"): raise ValueError("Expected PNG reference")
    if len(data)>32*1024*1024: raise ValueError("Reference too large")
    boundary=uuid.uuid4().hex
    name=uuid.uuid4().hex+".png"
    body=(f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n').encode()+data+f'\r\n--{boundary}--\r\n'.encode()
    req=Request(engine.base+"/upload/image",data=body,headers={"Content-Type":"multipart/form-data; boundary="+boundary})
    with urlopen(req,timeout=60) as response: result=json.load(response)
    if result.get("type")!="input": raise RuntimeError("Unexpected upload destination")
    return "/".join(filter(None,[result.get("subfolder"),result["name"]]))

def assemble(clips,output,ffmpeg="ffmpeg"):
    if not clips: raise ValueError("No clips")
    output=Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    temp=output.with_name(output.stem+".part.mp4")
    cmd=[ffmpeg,"-nostdin","-v","error","-y"]
    for clip in clips: cmd+=["-i",str(clip)]
    filters=[f"[{i}:v]scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24,format=yuv420p,setpts=PTS-STARTPTS[v{i}]" for i in range(len(clips))]
    filters.append("".join(f"[v{i}]" for i in range(len(clips)))+f"concat=n={len(clips)}:v=1:a=0[out]")
    try:
        subprocess.run(cmd+["-filter_complex",";".join(filters),"-map","[out]","-c:v","libx264","-crf","19","-movflags","+faststart",str(temp)],check=True,timeout=3600)
        temp.replace(output)
    finally: temp.unlink(missing_ok=True)
    return output

def produce(spec,folder,engine=None):
    engine=engine or VideoEngine()
    folder=Path(folder)
    scenes=spec["scenes"]
    if not scenes: raise ValueError("No scenes")
    from copy import deepcopy
    scenes=deepcopy(scenes)
    scenes[0]["values"]["reference"]=upload_reference(engine,spec["initial_reference"])
    results=chain(scenes,folder,lambda p:upload_reference(engine,p),engine)
    return assemble([r["video"] for r in results],folder/"film.mp4")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("manifest",type=Path)
    p.add_argument("folder",type=Path)
    p.add_argument("--endpoint",default="http://127.0.0.1:8188")
    a=p.parse_args()
    print(produce(json.loads(a.manifest.read_text(encoding="utf-8")),a.folder,VideoEngine(a.endpoint)))
