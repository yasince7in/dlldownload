"""Generate eased emotion tracks for authored facial shapes."""
import math
PROFILES={"neutral":(0,0,0,0),"happy":(.8,.2,0,0),"sad":(0,.35,.65,0),"angry":(0,0,.85,.15),"surprised":(0,.9,0,.7)}
CHANNELS=("smile","brow_raise","brow_frown","jaw_open")
def emotion_tracks(actor,shapes,cues,fps=30):
    if type(fps) is not int or not 24<=fps<=60: raise ValueError("Invalid fps")
    if set(shapes)!=set(CHANNELS) or len(set(shapes.values()))!=4: raise ValueError("Invalid emotion shapes")
    if not 1<=len(cues)<=1000: raise ValueError("Invalid cue count")
    frames={0:PROFILES["neutral"]}
    previous=0
    current=PROFILES["neutral"]
    for cue in cues:
        start,duration=cue["time"],cue.get("transition",.4)
        if any(type(x) not in (int,float) or not math.isfinite(x) for x in (start,duration)) or not 0<=start<=600 or not .1<=duration<=5 or start+duration>600: raise ValueError("Invalid cue timing")
        a,b=round(start*fps),round((start+duration)*fps)
        if a<previous: raise ValueError("Overlapping emotion cues")
        target=PROFILES.get(cue["emotion"])
        if target is None: raise ValueError("Unknown emotion")
        for f in range(a,b+1):
            t=(f-a)/(b-a)
            t=t*t*(3-2*t)
            frames[f]=tuple(x+(y-x)*t for x,y in zip(current,target))
        current=target
        previous=b
    return [{"object":actor,"shape":shapes[c],"keys":[{"time":f/fps,"value":v[i]} for f,v in sorted(frames.items())]} for i,c in enumerate(CHANNELS)]
