"""Configure existing rigid bodies in a trusted Blender scene."""
import math

def apply_physics(scene,bpy,spec):
    world=scene.rigidbody_world
    if world is None: raise ValueError("Scene requires a rigid body world")
    planned=[]
    seen=set()
    for item in spec["bodies"]:
        name=item["object"]
        obj=bpy.data.objects.get(name)
        if name in seen or obj is None or obj.rigid_body is None:
            raise ValueError("Missing or duplicate rigid body")
        seen.add(name)
        mass=item.get("mass",1)
        friction=item.get("friction",.5)
        bounce=item.get("restitution",.1)
        for value,lo,hi in ((mass,.001,10000),(friction,0,1),(bounce,0,1)):
            if type(value) not in (int,float) or not math.isfinite(value) or not lo<=value<=hi:
                raise ValueError("Invalid physics property")
        planned.append((obj.rigid_body,mass,friction,bounce))
    scene.use_gravity=True
    scene.gravity=(0,0,-9.81)
    world.substeps_per_frame=10
    world.solver_iterations=20
    for body,mass,friction,bounce in planned:
        body.mass=mass
        body.friction=friction
        body.restitution=bounce
    return len(planned)
