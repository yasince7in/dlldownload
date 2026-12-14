"""Schedule existing Blender armature actions on non-linear animation tracks."""
import math

def schedule(spec,bpy,fps=30):
    if type(fps) is not int or not 1<=fps<=60: raise ValueError("Invalid fps")
    planned=[]
    seen=set()
    for track in spec:
        rig=bpy.data.objects.get(track["rig"])
        if rig is None or rig.type!="ARMATURE": raise ValueError("Missing armature")
        layer=track.get("layer","Motion")
        blend=track.get("blend","REPLACE")
        if not isinstance(layer,str) or not layer or blend not in ("REPLACE","ADD","COMBINE"):
            raise ValueError("Invalid animation layer")
        identity=(rig.name,layer)
        if identity in seen: raise ValueError("Duplicate animation layer")
        seen.add(identity)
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
            repeat=clip.get("repeat",1)
            if type(repeat) not in (int,float) or not math.isfinite(repeat) or not 0.1<=repeat<=1000:
                raise ValueError("Invalid clip repeat")
            planned.append((rig,action,a,b,repeat,layer,blend))
    tracks={}
    for rig,action,a,b,repeat,layer,blend in planned:
        identity=(rig.name,layer)
        if identity not in tracks:
            data=rig.animation_data_create()
            tracks[identity]=data.nla_tracks.new()
            tracks[identity].name="Nova "+layer
        strip=tracks[identity].strips.new(action.name,a,action)
        if repeat!=1:
            length=strip.action_frame_end-strip.action_frame_start
            if length<=0: raise ValueError("Empty action")
            strip.repeat=repeat
            strip.scale=(b-a)/(length*repeat)
        strip.frame_end=b
        strip.extrapolation="NOTHING"
        strip.blend_type=blend
    return max((b for _,_,_,b,_,_,_ in planned),default=1)
