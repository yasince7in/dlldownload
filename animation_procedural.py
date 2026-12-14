"""Generate neutral-relative Euler gesture actions for calibrated bones."""
import math

def envelope(kind,t):
    if kind=="nod":
        return math.sin(2*math.pi*t)*math.sin(math.pi*t)**2
    if kind=="shrug":
        return math.sin(math.pi*t)**2
    if kind=="wave":
        return math.sin(4*math.pi*t)*math.sin(math.pi*t)**2
    if kind in ("walk","run"):
        return math.sin(2*math.pi*t)
    if kind=="breath":
        return (1-math.cos(2*math.pi*t))/2
    if kind in ("sit","stand"):
        s=t*t*(3-2*t)
        return s if kind=="sit" else 1-s
    raise ValueError("Unknown gesture")

def generate(bpy, spec, fps=30):
    if type(fps) is not int or not 1<=fps<=60:
        raise ValueError("Invalid fps")
    name=spec["name"]
    if bpy.data.actions.get(name) is not None:
        raise ValueError("Action already exists")
    rig=bpy.data.objects.get(spec["rig"])
    if rig is None or rig.type!="ARMATURE":
        raise ValueError("Missing armature")
    duration=spec.get("duration",1.2)
    if not math.isfinite(duration) or not 0.2<=duration<=10:
        raise ValueError("Invalid duration")
    kind=spec["kind"]
    envelope(kind,0)
    channels=[]
    seen=set()
    for item in spec["channels"]:
        bone=rig.pose.bones.get(item["bone"])
        axis=item["axis"]
        amplitude=item["amplitude"]
        if bone is None or bone.rotation_mode!="XYZ" or type(axis) is not int or axis not in (0,1,2) or not math.isfinite(amplitude) or abs(amplitude)>math.pi/2:
            raise ValueError("Invalid calibrated Euler channel")
        key=(bone.name,axis)
        if key in seen: raise ValueError("Duplicate channel")
        seen.add(key)
        phase=item.get("phase",0)
        if not math.isfinite(phase) or not 0<=phase<=1:
            raise ValueError("Invalid phase")
        if phase and kind not in ("walk","run","breath"):
            raise ValueError("Phase only supported for cyclic motion")
        channels.append((bone.path_from_id("rotation_euler"),axis,amplitude,phase))
    if not channels: raise ValueError("No gesture channels")
    action=bpy.data.actions.new(name)
    action.use_fake_user=True
    frames=max(2,round(duration*fps))
    for path,axis,amplitude,phase in channels:
        curve=action.fcurves.new(data_path=path,index=axis)
        for i in range(frames+1):
            point=curve.keyframe_points.insert(i+1,amplitude*envelope(kind,i/frames+phase))
            point.interpolation="LINEAR"
    return action
