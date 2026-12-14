"""Schedule existing Blender armature actions on non-linear animation tracks."""
import math

def schedule(spec,bpy,fps=30):
    if type(fps) is not int or not 1<=fps<=60: raise ValueError("Invalid fps")
    planned=[]
    for track in spec:
        rig=bpy.data.objects.get(track["rig"])
        if rig is None or rig.type!="ARMATURE": raise ValueError("Missing armature")
        last=0
        for clip in track["clips"]:
            action=bpy.data.actions.get(clip["action"])
            if action is None: raise ValueError("Missing action")
            start,duration=clip["start"],clip["duration"]
            if any(type(x) not in (int,float) or not math.isfinite(x) for x in (start,duration)) or start<0 or duration<=0 or start+duration>600:
                raise ValueError("Invalid clip timing")
            a=round(start*fps)+1
            b=round((start+duration)*fps)+1
            if a<last or b<=a: raise ValueError("Overlapping or empty clip")
            last=b
            planned.append((rig,action,a,b))
    tracks={}
    for rig,action,a,b in planned:
        if rig.name not in tracks:
            data=rig.animation_data_create()
            tracks[rig.name]=data.nla_tracks.new()
            tracks[rig.name].name="Nova Motion"
        strip=tracks[rig.name].strips.new(action.name,a,action)
        strip.frame_end=b
        strip.extrapolation="NOTHING"
    return max((b for _,_,_,b in planned),default=1)
