"""Animate attachment influence for authored prop and hand targets."""
import math

def attach_props(bpy,tracks,fps=30):
    if type(fps) is not int or not 24<=fps<=60: raise ValueError("Invalid fps")
    planned=[]
    seen=set()
    for track in tracks:
        obj=bpy.data.objects.get(track["object"])
        rig=bpy.data.objects.get(track["rig"])
        if obj is None or rig is None or obj==rig or rig.type!="ARMATURE":
            raise ValueError("Invalid attachment objects")
        if obj.name in seen or obj.rigid_body is not None:
            raise ValueError("Duplicate prop or unsupported rigid body")
        seen.add(obj.name)
        bone=track["bone"]
        if rig.pose.bones.get(bone) is None: raise ValueError("Missing hand bone")
        keys=[]
        last=0
        for key in track["keys"]:
            t,v=key["time"],key["value"]
            if type(t) not in (int,float) or not math.isfinite(t) or not 0<=t<=600 or type(v) not in (int,float) or v not in (0,1):
                raise ValueError("Invalid attachment key")
            frame=round(t*fps)+1
            if frame<=last: raise ValueError("Keys must increase")
            keys.append((frame,v))
            last=frame
        if not keys: raise ValueError("Missing attachment keys")
        planned.append((obj,rig,bone,keys))
    end=1
    for obj,rig,bone,keys in planned:
        c=obj.constraints.get("Nova Grip")
        if c is None:
            c=obj.constraints.new("COPY_TRANSFORMS")
            c.name="Nova Grip"
        c.target=rig
        c.subtarget=bone
        c.target_space="WORLD"
        c.owner_space="WORLD"
        for frame,value in keys:
            c.influence=value
            c.keyframe_insert(data_path="influence",frame=frame)
            end=max(end,frame)
    return end
