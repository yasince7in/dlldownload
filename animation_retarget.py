"""Transfer local rotational deltas between mapped humanoid bones."""
from animation_rig_mapping import inspect_rig

def retarget_pose(bpy, source, target, roles=None):
    if source==target:
        raise ValueError("Source and target must differ")
    src=bpy.data.objects.get(source)
    dst=bpy.data.objects.get(target)
    sm=inspect_rig(bpy,source)["mapping"]
    dm=inspect_rig(bpy,target)["mapping"]
    selected=sorted(set(sm)&set(dm)) if roles is None else list(roles)
    if not selected or len(set(selected))!=len(selected):
        raise ValueError("Missing or duplicate roles")
    planned=[]
    for role in selected:
        if role not in sm or role not in dm:
            raise ValueError("Unmapped role: "+role)
        a=src.pose.bones[sm[role]]
        b=dst.pose.bones[dm[role]]
        # Express the source local rotation in target rest-bone axes.
        sa=a.bone.matrix_local.to_quaternion()
        sb=b.bone.matrix_local.to_quaternion()
        basis=sb.inverted() @ sa
        delta=a.matrix_basis.to_quaternion()
        q=basis @ delta @ basis.inverted()
        planned.append((b,q.normalized()))
    for bone,q in planned:
        bone.rotation_mode="QUATERNION"
        bone.rotation_quaternion=q
    return selected
