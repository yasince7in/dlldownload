"""Convert explicit emotion cues into calibrated facial shape tracks."""
import math

PRESETS={
    "neutral":{},
    "happy":{"smile":.85,"cheek_raise":.5},
    "sad":{"brow_inner_up":.7,"frown":.65},
    "angry":{"brow_down":.85,"lip_press":.6},
    "surprised":{"brow_up":.85,"eye_wide":.8},
    "fear":{"brow_inner_up":.75,"eye_wide":.65,"frown":.35},
}

def plan_emotions(mesh,cues,mapping,duration,fps=24):
    if type(fps) is not int or not 1<=fps<=60 or not math.isfinite(duration) or not 0<duration<=120:
        raise ValueError("Invalid timeline")
    if len(set(mapping.values()))!=len(mapping):
        raise ValueError("Duplicate shape mapping")
    end=round(duration*fps)
    tracks={role:{0:0.,end:0.} for role in mapping}
    previous=0
    for cue in cues:
        a,b=cue["start"],cue["end"]
        intensity=cue.get("intensity",1.)
        emotion=cue["emotion"]
        if emotion not in PRESETS or not all(math.isfinite(x) for x in (a,b,intensity)) or not previous<=a<b<=duration or not 0<=intensity<=1:
            raise ValueError("Invalid emotion cue")
        first,last=round(a*fps),round(b*fps)
        ramp=min(max(1,round(.2*fps)),(last-first)//2)
        if ramp:
            for role,keys in tracks.items():
                peak=PRESETS[emotion].get(role,0)*intensity
                keys.update({first:0.,first+ramp:peak,last-ramp:peak,last:0.})
        previous=b
    return [{"object":mesh,"shape":mapping[role],"keys":[{"time":f/fps,"value":v} for f,v in sorted(keys.items())]} for role,keys in tracks.items()]
