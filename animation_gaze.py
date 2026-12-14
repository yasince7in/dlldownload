"""Schedule gaze constraints on authored eye or head bones."""
import math

def apply_gaze(bpy,tracks,fps=30):
    if type(fps) is not int or not 24<=fps<=60: raise ValueError("Invalid fps")
    planned=[]
    seen=set()
    for track in tracks:
        rig=bpy.data.objects.get(track["rig"])
        target=bpy.data.objects.get(track["target"])
        if rig is None or rig.type!="ARMATURE" or target is None or target==rig:
            raise ValueError("Invalid gaze rig or target")
        bone=rig.pose.bones.get(track["bone"])
        if bone is None: raise ValueError("Missing gaze bone")
        identity=(rig.name,bone.name)
        if identity in seen: raise ValueError("Duplicate gaze bone")
        seen.add(identity)
        keys=[]
        last=0
        for key in track["keys"]:
            t,v=key["time"],key["value"]
            if any(type(x) not in (int,float) or not math.isfinite(x) for x in (t,v)) or not 0<=t<=600 or not 0<=v<=1:
                raise ValueError("Invalid gaze key")
            frame=round(t*fps)+1
            if frame<=last: raise ValueError("Gaze keys must increase")
            keys.append((frame,v))
            last=frame
        if not keys: raise ValueError("Missing gaze keys")
        planned.append((bone,target,keys))
    end=1
    for bone,target,keys in planned:
        c=bone.constraints.get("Nova Gaze")
        if c is None:
            c=bone.constraints.new("DAMPED_TRACK")
            c.name="Nova Gaze"
        c.target=target
        c.track_axis="TRACK_Y"
        for frame,value in keys:
            c.influence=value
            c.keyframe_insert(data_path="influence",frame=frame)
            end=max(end,frame)
    return end
