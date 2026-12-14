"""Blender terrain queries and evaluated bone trajectory sampling."""
import math

def ground_at(scene, depsgraph, x, y, top=100.0, depth=200.0):
    from mathutils import Vector
    if not all(math.isfinite(v) for v in (x,y,top,depth)) or depth<=0:
        raise ValueError("Invalid ray")
    hit, location, normal, index, obj, matrix = scene.ray_cast(
        depsgraph, Vector((x,y,top)), Vector((0,0,-1)), distance=depth)
    if not hit:
        return None
    return {"position":list(location),"normal":list(normal),"object":obj.name,
            "slope":math.degrees(math.acos(max(-1,min(1,normal.z))))}

def sample_bone(bpy, rig_name, bone_name, first, last):
    scene=bpy.context.scene
    if type(first) is not int or type(last) is not int or not 1<=first<=last or last-first>36000:
        raise ValueError("Invalid frame range")
    rig=bpy.data.objects.get(rig_name)
    if rig is None or rig.type!="ARMATURE" or rig.pose.bones.get(bone_name) is None:
        raise ValueError("Missing rig or bone")
    previous=scene.frame_current
    subframe=scene.frame_subframe
    points=[]
    try:
        for frame in range(first,last+1):
            scene.frame_set(frame)
            evaluated=rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
            points.append(list(evaluated.matrix_world @ evaluated.pose.bones[bone_name].tail))
    finally:
        scene.frame_set(previous,subframe=subframe)
    return points
