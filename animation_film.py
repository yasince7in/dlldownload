"""Local cinematic proof-of-concept production orchestrator."""
import argparse
import math
import json
import subprocess
import tempfile
import time
from pathlib import Path
from animation_dialogue import build_dialogue,render_dialogue

def produce(spec,output,blender="blender",piper="piper",ffmpeg="ffmpeg"):
    output=Path(output).resolve()
    if output.exists() or output.suffix.lower()!=".mp4":
        raise ValueError("Expected new MP4")
    quality=spec.get("quality","preview")
    if quality not in ("preview","720p","1080p"):
        raise ValueError("Invalid quality")
    started=time.monotonic()
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        work=Path(folder)
        timeline=build_dialogue(spec["dialogue"],spec["voices"],work/"voices",piper=piper)
        fps=16 if quality=="preview" else 24
        duration=math.ceil(max(2,timeline["duration"]+0.4)*fps)/fps
        if duration>120 or len(timeline["cues"])>64:
            raise ValueError("Scene exceeds 120 seconds or 64 audio cues")
        silent=work/"silent.mp4"
        script=Path(__file__).with_name("animation_cinematic_demo.py").resolve()
        subprocess.run([blender,"-b","-t","2","--python-exit-code","1","--python",str(script),"--",str(silent),"--quality",quality,"--duration",str(duration)],check=True,timeout=7200)
        final=work/"final.mp4"
        render_dialogue(silent,final,timeline,duration,ffmpeg)
        if final.stat().st_size<1024:
            raise ValueError("Invalid rendered output")
        final.replace(output)
    return {"output":str(output),"quality":quality,"duration":duration,"dialogue_duration":timeline["duration"],"elapsed":round(time.monotonic()-started,3),"mode":"procedural_demo"}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("manifest")
    p.add_argument("output")
    p.add_argument("--blender",default="blender")
    p.add_argument("--piper",default="piper")
    p.add_argument("--ffmpeg",default="ffmpeg")
    a=p.parse_args()
    spec=json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    print(json.dumps(produce(spec,a.output,a.blender,a.piper,a.ffmpeg),ensure_ascii=False))
