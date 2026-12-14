"""Compile sequential dialogue into speaker and listener cues."""
import math

def compile_dialogue(cast,turns):
    if not isinstance(cast,list) or not 2<=len(cast)<=32 or any(not isinstance(c,str) or not c.strip() for c in cast) or len(set(cast))!=len(cast):
        raise ValueError("Invalid cast")
    if not isinstance(turns,list) or not 1<=len(turns)<=1000:
        raise ValueError("Invalid dialogue")
    timeline=[]
    cursor=0.0
    for turn in turns:
        speaker=turn["speaker"]
        duration=turn["duration"]
        pause=turn.get("pause",.3)
        dialogue=turn["dialogue"]
        if speaker not in cast or not isinstance(dialogue,str) or not dialogue.strip():
            raise ValueError("Invalid speaker or dialogue")
        if any(type(x) not in (int,float) or not math.isfinite(x) for x in (duration,pause)) or not .1<=duration<=120 or not 0<=pause<=10:
            raise ValueError("Invalid timing")
        end=round(cursor+duration,6)
        if end>600: raise ValueError("Scene exceeds 600 seconds")
        timeline.append({"speaker":speaker,"dialogue":dialogue,"start":cursor,"end":end,"listeners":[{"actor":c,"target":speaker,"start":cursor,"end":end} for c in cast if c!=speaker]})
        cursor=round(end+pause,6)
    return {"duration":timeline[-1]["end"],"turns":timeline}

def plan_camera(cues,actors,fps=24):
    if type(fps) is not int or not 1<=fps<=60 or not 2<=len(actors)<=8:
        raise ValueError("Invalid staging settings")
    shots=[{"frame":1,"target":None}]
    gaze=[]
    last=0
    for cue in cues:
        speaker=cue["character"]
        start,end=cue["start"],cue["end"]
        if speaker not in actors or not all(math.isfinite(v) for v in (start,end)) or not last<=start<end<=120:
            raise ValueError("Invalid cue")
        first=round(start*fps)+1
        stop=max(first+1,round(end*fps)+1)
        if end-start>=0.8:
            shot={"frame":first,"target":speaker}
            if shots[-1]["frame"]==first: shots[-1]=shot
            elif shots[-1]["target"]!=speaker: shots.append(shot)
        gaze.extend({"actor":a,"target":speaker,"first":first,"last":stop-1} for a in actors if a!=speaker)
        last=end
    return {"shots":shots,"gaze":gaze}

def apply_cuts(scene,cameras,shots):
    for shot in shots:
        key=shot["target"] if shot["target"] is not None else "wide"
        if key not in cameras or cameras[key].type!="CAMERA":
            raise ValueError("Missing camera: "+str(key))
    for shot in shots:
        key=shot["target"] if shot["target"] is not None else "wide"
        marker=scene.timeline_markers.new("Nova shot "+str(shot["frame"]),frame=shot["frame"])
        marker.camera=cameras[key]
    if shots:
        first=shots[0]["target"]
        scene.camera=cameras[first if first is not None else "wide"]
