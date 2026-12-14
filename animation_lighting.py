"""Apply lighting profiles to authored key, fill and rim area lights."""
import math
PROFILES={
 "studio":((1000,(1,.91,.82)),(450,(.78,.88,1)),(800,(1,1,1))),
 "daylight":((1400,(1,.95,.85)),(650,(.78,.9,1)),(500,(1,.95,.85))),
 "night":((180,(.48,.65,1)),(45,(.65,.75,1)),(350,(.3,.5,1))),
 "dramatic":((900,(1,.72,.48)),(80,(.55,.7,1)),(1200,(.65,.8,1))),
}
def apply_lighting(bpy,spec):
    profile=spec.get("profile","studio")
    if profile not in PROFILES: raise ValueError("Unknown lighting profile")
    scale=spec.get("intensity",1)
    if type(scale) not in (int,float) or not math.isfinite(scale) or not 0.01<=scale<=10:
        raise ValueError("Invalid lighting intensity")
    names=[spec[k] for k in ("key","fill","rim")]
    if len(set(names))!=3: raise ValueError("Three distinct lights required")
    lights=[bpy.data.objects.get(n) for n in names]
    if any(o is None or o.type!="LIGHT" or o.data.type!="AREA" for o in lights):
        raise ValueError("Expected three authored area lights")
    for obj,(energy,color) in zip(lights,PROFILES[profile]):
        obj.data.energy=energy*scale
        obj.data.color=color
    return profile
