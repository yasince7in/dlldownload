import json
import subprocess
from pathlib import Path
from effect_director import plan

def duration(clip):
    result=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","json",str(clip)],capture_output=True,text=True,check=True,timeout=30)
    return float(json.loads(result.stdout)["format"]["duration"])

def prepare(config,clips,workspace,measure=duration):
    if not config.get("auto_foley") or config.get("effects"):
        return config
    scenes=config["scenes"]
    if len(scenes)!=len(clips): raise ValueError("Scene count mismatch")
    descriptions=[dict(scene,duration=measure(clip)) for scene,clip in zip(scenes,clips)]
    effects=plan(descriptions,Path(workspace)/"effects.local",generate_missing=True)
    return dict(config,effects=effects)
