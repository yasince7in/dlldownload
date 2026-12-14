"""Run the existing Nova components as one pipeline."""
import argparse
import json
from pathlib import Path
from nova_ai_video import VideoEngine
from nova_gpu import readiness
from nova_director import direct,compile_production
from nova_production import produce
from nova_spoken_film import speak_film

def run(config,folder):
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    engine=VideoEngine(config.get("comfyui","http://127.0.0.1:8188"))
    report=readiness(engine)
    if not report["comfyui"] or not report["ffmpeg"]:
        raise RuntimeError("ComfyUI and FFmpeg must be running/installed: "+str(report.get("connection_error","")))
    template=json.loads(Path(config["workflow"]).read_text(encoding="utf-8"))
    missing={n["class_type"] for n in template.values()}-set(report["nodes"])
    if missing: raise RuntimeError("Missing workflow nodes: "+", ".join(sorted(missing)))
    reference=Path(config["reference"])
    if not reference.is_file(): raise ValueError("Missing reference image")
    plan=direct(config["story"],config["cast"],config["director_model"],config.get("ollama","http://127.0.0.1:11434"))
    spec=compile_production(plan,config["cast"],template,config["bindings"],config["defaults"],reference)
    (folder/"production.json").write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding="utf-8")
    film=produce(spec,folder,engine)
    if config.get("voices") and any(s.get("dialogue") for s in spec["scenes"]):
        clips=[folder/f"scene-{i:03}.mp4" for i in range(1,len(spec["scenes"])+1)]
        return speak_film(spec,clips,film,folder/"spoken.mp4",config["voices"],piper=config.get("piper","piper"))
    return film

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("config",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    print(run(json.loads(a.config.read_text(encoding="utf-8")),a.output))
