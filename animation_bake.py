"""Sample source animation and bake mapped quaternion rotations."""
from animation_retarget import retarget_pose
from animation_rig_mapping import inspect_rig

def bake(bpy,source,target,name,first,last,roles=None):
    if type(first) is not int or type(last) is not int or not 1<=first<=last or last-first>36000:
        raise ValueError("Invalid bake range")
    if source==target or bpy.data.actions.get(name) is not None:
        raise ValueError("Invalid bake identity")
    mapping=inspect_rig(bpy,target)["mapping"]
    inspect_rig(bpy,source)
    rig=bpy.data.objects[target]
    if rig.animation_data and (rig.animation_data.action or len(rig.animation_data.nla_tracks)):
        raise ValueError("Bake target must have no active animation")
    scene=bpy.context.scene
    original=scene.frame_current
    data=rig.animation_data_create()
    action=bpy.data.actions.new(name)
    data.action=action
    previous={}
    try:
        for frame in range(first,last+1):
            scene.frame_set(frame)
            selected=retarget_pose(bpy,source,target,roles)
            for role in selected:
                bone=rig.pose.bones[mapping[role]]
                q=bone.rotation_quaternion.copy()
                if role in previous and q.dot(previous[role])<0:
                    q.negate()
                bone.rotation_quaternion=q
                previous[role]=q.copy()
                bone.keyframe_insert(data_path="rotation_quaternion",frame=frame)
        for curve in action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation="LINEAR"
        action.use_fake_user=True
    except Exception:
        data.action=None
        bpy.data.actions.remove(action)
        raise
    finally:
        scene.frame_set(original)
    return action
