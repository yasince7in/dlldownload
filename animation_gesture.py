"""Schedule existing gesture actions inside authored dialogue intervals."""
import math
import random

def plan_gestures(rig, dialogue, actions, seed=42):
    rng=random.Random(seed)
    clips=[]
    last=0
    for cue in dialogue:
        start,end=cue["start"],cue["end"]
        if not all(type(v) in (int,float) and math.isfinite(v) for v in (start,end)) or not 0<=last<=start<end<=600:
            raise ValueError("Invalid dialogue interval")
        last=end
        choices=actions.get(cue.get("emotion","neutral"),actions.get("neutral",[]))
        if not choices or end-start<0.8:
            continue
        action=rng.choice(choices)
        duration=min(1.4,end-start)
        offset=min(0.2,(end-start-duration)/2)
        clips.append({"action":action,"start":start+offset,"duration":duration})
    return {"rig":rig,"clips":clips}
