"""Convert externally aligned Turkish phonemes to authored mouth shapes."""
import math
GROUPS={"closed":"bmp","teeth":"fv","wide":"eiı","round":"ouöü","open":"a","tongue":"ldtnrszşçcj","back":"kgğhy"}
MAP={p:shape for shape,letters in GROUPS.items() for p in letters}
def compile_visemes(phonemes,object_name,shapes,fps=30):
    if type(fps) is not int or not 1<=fps<=60: raise ValueError("Invalid fps")
    if not isinstance(phonemes,list) or not 1<=len(phonemes)<=10000: raise ValueError("Invalid phonemes")
    if not isinstance(shapes,dict) or not set(GROUPS)<=shapes.keys() or len(set(shapes.values()))!=len(shapes): raise ValueError("Missing or duplicate mouth shapes")
    frames={}
    last=0
    for item in phonemes:
        a,b=item["start"],item["end"]
        if any(type(x) not in (int,float) or not math.isfinite(x) for x in (a,b)) or not last<=a<b<=600: raise ValueError("Invalid phoneme timing")
        p=item["phoneme"]
        if p not in MAP and p not in ("sil","pau"): raise ValueError("Unknown phoneme: "+p)
        first,stop=round(a*fps),round(b*fps)
        if stop>first:
            frames[first]=MAP.get(p)
            frames[stop]=None
        last=b
    frames.setdefault(0,None)
    return [{"object":object_name,"shape":shapes[group],"keys":[{"time":f/fps,"value":float(active==group)} for f,active in sorted(frames.items())]} for group in GROUPS]
