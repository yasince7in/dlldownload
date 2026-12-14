"""Configure an authored Blender camera for cinematic shots."""
import math
PRESETS={"wide":(24,5.6),"medium":(50,4.0),"close":(85,2.8),"portrait":(105,2.0)}

def configure_camera(scene,bpy,spec):
    camera=bpy.data.objects.get(spec["camera"])
    target=bpy.data.objects.get(spec["target"])
    if camera is None or camera.type!="CAMERA" or target is None or target==camera:
        raise ValueError("Invalid camera or focus target")
    preset=spec.get("preset","medium")
    if preset not in PRESETS: raise ValueError("Unknown shot preset")
    lens,aperture=PRESETS[preset]
    lens=spec.get("lens",lens)
    aperture=spec.get("aperture",aperture)
    if any(type(x) not in (int,float) or not math.isfinite(x) for x in (lens,aperture)) or not 14<=lens<=200 or not 1.2<=aperture<=16:
        raise ValueError("Invalid optical settings")
    camera.data.lens=lens
    camera.data.dof.use_dof=True
    camera.data.dof.focus_object=target
    camera.data.dof.aperture_fstop=aperture
    constraint=camera.constraints.get("Nova Target")
    if constraint is None:
        constraint=camera.constraints.new("TRACK_TO")
        constraint.name="Nova Target"
    constraint.target=target
    constraint.track_axis="TRACK_NEGATIVE_Z"
    constraint.up_axis="UP_Y"
    scene.camera=camera
    return camera
