"""Apply authored world-space foot contact intervals to an existing armature."""
import math

def apply_foot_ik(bpy, tracks, fps=30):
    if type(fps) is not int or not 1<=fps<=60:
        raise ValueError("Invalid fps")
    planned=[]
    seen=set()
    for track in tracks:
        rig=bpy.data.objects.get(track["rig"])
        if rig is None or rig.type!="ARMATURE":
            raise ValueError("Missing armature")
        bone=rig.pose.bones.get(track["bone"])
        if bone is None or bone.parent is None:
            raise ValueError("Missing two-bone IK chain")
        identity=(rig.name,bone.name)
        if identity in seen:
            raise ValueError("Duplicate foot track")
        seen.add(identity)
        if bone.constraints.get("Nova Foot IK") is not None:
            raise ValueError("Foot IK already configured")
        contacts=[]
        last=0
        pole=None
        if track.get("pole"):
            pole=bpy.data.objects.get(track["pole"])
            if pole is None: raise ValueError("Missing pole target")
        angle=track.get("pole_angle",0)
        if type(angle) not in (int,float) or not math.isfinite(angle):
            raise ValueError("Invalid pole angle")
        for contact in track["contacts"]:
            start,end=contact["start"],contact["end"]
            p=contact["position"]
            if any(type(v) not in (int,float) or not math.isfinite(v) for v in (start,end,*p)) or len(p)!=3 or not 0<=start<end<=600:
                raise ValueError("Invalid contact")
            a,b=round(start*fps)+1,round(end*fps)+1
            if a<=last or b<=a:
                raise ValueError("Overlapping or empty contact")
            contacts.append((a,b,p))
            last=b+1
        if contacts:
            planned.append((rig,bone,contacts,pole,angle))
    finish=1
    for rig,bone,contacts,pole,angle in planned:
        target=bpy.data.objects.new("Nova Foot "+rig.name+" "+bone.name,None)
        bpy.context.scene.collection.objects.link(target)
        constraint=bone.constraints.new("IK")
        constraint.name="Nova Foot IK"
        constraint.target=target
        constraint.chain_count=2
        constraint.use_stretch=False
        if pole is not None:
            constraint.pole_target=pole
            constraint.pole_angle=angle
        for a,b,p in contacts:
            for frame in (a,b):
                target.location=p
                target.keyframe_insert(data_path="location",frame=frame)
            for frame,value in ((a-1,0),(a,1),(b,1),(b+1,0)):
                if frame>=1:
                    constraint.influence=value
                    constraint.keyframe_insert(data_path="influence",frame=frame)
            finish=max(finish,b+1)
    return finish
