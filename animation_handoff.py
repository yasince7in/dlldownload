"""Switch prop ownership between authored hand bones at exact frames."""
import math

def apply_handoffs(bpy, tracks, fps=30):
    if type(fps) is not int or not 1<=fps<=60:
        raise ValueError("Invalid fps")
    planned=[]
    seen=set()
    for track in tracks:
        obj=bpy.data.objects.get(track["object"])
        if obj is None or obj.type=="ARMATURE" or obj.rigid_body is not None or obj.name in seen:
            raise ValueError("Invalid handoff prop")
        if len(obj.constraints):
            raise ValueError("Handoff requires an unconstrained prop")
        seen.add(obj.name)
        events=[]
        last=0
        for event in track["events"]:
            t=event["time"]
            if type(t) not in (int,float) or not math.isfinite(t) or not 0<=t<=600:
                raise ValueError("Invalid handoff time")
            frame=round(t*fps)+1
            rig=bpy.data.objects.get(event["rig"])
            if frame<=last or rig is None or rig.type!="ARMATURE" or rig.pose.bones.get(event["bone"]) is None:
                raise ValueError("Invalid handoff target or timing")
            events.append((frame,rig,event["bone"]))
            last=frame
        if not events or events[0][0]!=1:
            raise ValueError("Initial owner required at frame one")
        planned.append((obj,events))
    end=1
    for obj,events in planned:
        constraints={}
        for _,rig,bone in events:
            key=(rig.name,bone)
            if key not in constraints:
                c=obj.constraints.new("COPY_TRANSFORMS")
                c.name="Nova Handoff "+rig.name+" "+bone
                c.target=rig
                c.subtarget=bone
                c.target_space="WORLD"
                c.owner_space="WORLD"
                constraints[key]=c
        for frame,rig,bone in events:
            for key,c in constraints.items():
                if frame>1:
                    c.keyframe_insert(data_path="influence",frame=frame-1)
                c.influence=float(key==(rig.name,bone))
                c.keyframe_insert(data_path="influence",frame=frame)
            end=max(end,frame)
    return end
