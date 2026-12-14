"""Inspect trusted local project configuration before expensive rendering."""
import json
import shutil
from pathlib import Path

def check(root):
    root=Path(root)
    issues=[]
    for name in ("ffmpeg","ffprobe"):
        if not shutil.which(name): issues.append("Missing executable: "+name)
    try:
        config=json.loads((root/"project.local.json").read_text(encoding="utf-8"))
        if not isinstance(config,dict): raise ValueError()
    except (OSError,ValueError):
        return {"configured":False,"ready":False,"issues":issues+["Missing or invalid project.local.json"]}
    def asset(value,label,directory=False):
        if not isinstance(value,str) or not value:
            issues.append("Missing setting: "+label)
            return
        p=root/value
        if not (p.is_dir() if directory else p.is_file()):
            issues.append("Missing asset: "+label)
    for key in ("render_engine","lip_engine","quality_engine"):
        asset(config.get(key),key)
    cast=config.get("characters",{"default":config})
    if not isinstance(cast,dict) or not cast:
        issues.append("Invalid character cast")
    else:
        for name,entry in cast.items():
            if not isinstance(entry,dict):
                issues.append("Invalid character: "+name)
                continue
            asset(entry.get("reference"),name+".reference")
            if entry.get("expressive_engine"):
                asset(entry.get("expressive_engine"),name+".expressive_engine")
                asset(entry.get("voice_reference"),name+".voice_reference")
            else:
                if not shutil.which("piper") and "Missing executable: piper" not in issues:
                    issues.append("Missing executable: piper")
                asset(entry.get("voice_model"),name+".voice_model")
                voice=entry.get("voice_model")
                if isinstance(voice,str): asset(voice+".json",name+".voice_config")
    for key in ("speech_model","speaker_model","face_detector","face_recognizer","soundtrack"):
        if config.get(key): asset(config[key],key,key in ("speech_model","speaker_model"))
    thresholds=config.get("thresholds")
    if not isinstance(thresholds,dict) or not thresholds:
        issues.append("Missing quality thresholds")
    return {"configured":True,"ready":not issues,"issues":issues,"gpu_verified":False}
