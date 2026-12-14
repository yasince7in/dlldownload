"""Map common humanoid bone names without guessing local rotation axes."""
import re

def normalize(name):
    return re.sub(r"[^a-z0-9]","",name.split(":")[-1].lower())

ALIASES={"head":["head"],"neck":["neck"],"hips":["hips","pelvis"],"spine":["spine"],"chest":["spine1","chest"]}
for side,short in (("left","l"),("right","r")):
    for role,names in {
        "upper_arm":["arm","upperarm"],"forearm":["forearm","lowerarm"],
        "hand":["hand"],"thigh":["upleg","thigh"],"shin":["leg","shin","calf"],"foot":["foot"]
    }.items():
        ALIASES[side+"_"+role]=[v for n in names for v in (side+n,n+short,"def"+n+short)]

def map_bones(names):
    index={}
    for name in names:
        index.setdefault(normalize(name),[]).append(name)
    mapping={}
    ambiguous={}
    missing=[]
    for role,aliases in ALIASES.items():
        candidates=sorted({n for a in aliases for n in index.get(a,[])})
        if len(candidates)==1:
            mapping[role]=candidates[0]
        elif candidates:
            ambiguous[role]=candidates
        else:
            missing.append(role)
    return {"mapping":mapping,"ambiguous":ambiguous,"missing":missing}

def inspect_rig(bpy,name):
    rig=bpy.data.objects.get(name)
    if rig is None or rig.type!="ARMATURE":
        raise ValueError("Missing armature")
    return map_bones([bone.name for bone in rig.data.bones])
