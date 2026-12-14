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
