"""Animate authored facial blendshapes without changing character identity."""
import math

def animate_face(bpy,tracks,fps=30):
    if type(fps) is not int or not 1<=fps<=60: raise ValueError("Invalid fps")
    planned=[]
    seen=set()
    for track in tracks:
        obj=bpy.data.objects.get(track["object"])
        if obj is None or obj.type!="MESH" or obj.data.shape_keys is None:
            raise ValueError("Missing facial mesh")
        name=track["shape"]
        identity=(obj.name,name)
        if identity in seen or name=="Basis": raise ValueError("Invalid or duplicate shape track")
        seen.add(identity)
        shape=obj.data.shape_keys.key_blocks.get(name)
        if shape is None: raise ValueError("Missing facial shape: "+name)
        previous=0
        for key in track["keys"]:
            t,v=key["time"],key["value"]
            if any(type(x) not in (int,float) or not math.isfinite(x) for x in (t,v)) or not 0<=t<=600 or not 0<=v<=1:
                raise ValueError("Invalid facial keyframe")
            frame=round(t*fps)+1
            if frame<=previous: raise ValueError("Facial keys must increase")
            previous=frame
            planned.append((shape,frame,v))
    for shape,frame,value in planned:
        shape.value=value
        shape.keyframe_insert(data_path="value",frame=frame)
    return max((frame for _,frame,_ in planned),default=1)
