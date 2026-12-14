"""Attach local character dialogue to rendered scenes without silently truncating speech."""
import json
import subprocess
from pathlib import Path
from animation_dialogue import build_dialogue
from animation_audio import mux

def duration(path,ffprobe="ffprobe"):
    result=subprocess.check_output([ffprobe,"-v","error","-show_entries","format=duration","-of","json",str(path)],timeout=30)
    return float(json.loads(result)["format"]["duration"])

def speak_film(spec,clips,film,output,profiles,piper="piper",ffmpeg="ffmpeg",ffprobe="ffprobe",builder=build_dialogue,mixer=mux):
    scenes=spec["scenes"]
    if len(scenes)!=len(clips) or not scenes: raise ValueError("Scene and clip count mismatch")
    output=Path(output)
    tracks=[]
    offset=0.0
    for i,(scene,clip) in enumerate(zip(scenes,clips)):
        seconds=duration(clip,ffprobe)
        lines=scene.get("dialogue",[])
        if lines:
            timeline=builder(lines,profiles,output.parent/"voices"/str(i),piper=piper)
            if timeline["duration"]>seconds+0.001: raise ValueError(f"Scene {i+1}: speech exceeds video duration")
            for cue in timeline["cues"]:
                tracks.append({"file":cue["file"],"start":offset+cue["start"],"gain":cue.get("gain",1)})
        offset+=seconds
    if not tracks: raise ValueError("No dialogue")
    if len(tracks)>64: raise ValueError("Audio mixer supports at most 64 tracks")
    actual=duration(film,ffprobe)
    if abs(actual-offset)>0.1: raise ValueError("Assembled film timing differs from scene timing")
    mixer(film,output,tracks,actual,ffmpeg=ffmpeg)
    return output
