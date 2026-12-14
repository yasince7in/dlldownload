"""Run: blender -b -t 8 --python nova_fire_cinema.py -- /absolute/output preview"""
import bpy, sys, math
from pathlib import Path
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if not args: raise SystemExit("Output directory required")
out=Path(args[0]).resolve();out.mkdir(parents=True,exist_ok=True)
quality=args[1] if len(args)>1 else "preview"
if quality not in ("preview","cinema"):raise ValueError("Unknown quality")
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.frame_start=1;s.frame_end=72;s.render.fps=24
def cube(name,location,scale):
    bpy.ops.mesh.primitive_cube_add(size=2,location=location)
    o=bpy.context.object;o.name=name;o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return o
domain=cube("Fire volume",(0,0,2.5),(2,2,2.5))
m=domain.modifiers.new("Gas simulation","FLUID");m.fluid_type="DOMAIN"
d=m.domain_settings;d.domain_type="GAS";d.resolution_max=48 if quality=="preview" else 128
d.cache_type="ALL";d.cache_directory=str(out/"cache");d.cache_frame_start=1;d.cache_frame_end=72
d.use_noise=quality=="cinema"
bpy.ops.mesh.primitive_uv_sphere_add(radius=.48,location=(0,0,.65))
source=bpy.context.object;source.name="Fuel emitter"
f=source.modifiers.new("Fuel","FLUID");f.fluid_type="FLOW";f.flow_settings.flow_type="BOTH";f.flow_settings.flow_behavior="INFLOW";source.hide_render=True
mat=bpy.data.materials.new("Fire and smoke");mat.use_nodes=True
n=mat.node_tree.nodes;n.clear();v=n.new("ShaderNodeVolumePrincipled");o=n.new("ShaderNodeOutputMaterial")
v.inputs["Density"].default_value=2.5;v.inputs["Blackbody Intensity"].default_value=3
v.inputs["Temperature Attribute"].default_value="temperature"
mat.node_tree.links.new(v.outputs["Volume"],o.inputs["Volume"]);domain.data.materials.append(mat)
floor=cube("Ground",(0,0,-.12),(8,8,.1))
mat=bpy.data.materials.new("Charcoal");mat.diffuse_color=(.035,.028,.025,1);floor.data.materials.append(mat)
from mathutils import Vector
def aim(obj,point):obj.rotation_euler=(Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add(location=(7,-9,4));s.camera=bpy.context.object;aim(s.camera,(0,0,2));s.camera.data.lens=48
bpy.ops.object.light_add(type="AREA",location=(3,-4,5));light=bpy.context.object;light.data.energy=350;light.data.shape="DISK";light.data.size=4;aim(light,(0,0,1))
s.world=bpy.data.worlds.new("Dark studio");s.world.use_nodes=True;s.world.node_tree.nodes["Background"].inputs[0].default_value=(.025,.025,.025,1)
s.render.engine="CYCLES";s.cycles.samples=16 if quality=="preview" else 96;s.cycles.use_denoising=True
s.render.resolution_x=640 if quality=="preview" else 1920;s.render.resolution_y=360 if quality=="preview" else 1080;s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG";s.render.filepath=str(out/"frame_")
bpy.ops.object.select_all(action="DESELECT");domain.select_set(True);bpy.context.view_layer.objects.active=domain
bpy.ops.wm.save_as_mainfile(filepath=str(out/"fire.blend"))
result=bpy.ops.fluid.bake_all()
if "FINISHED" not in result:raise RuntimeError("Fluid bake failed")
bpy.ops.wm.save_as_mainfile(filepath=str(out/"fire.blend"))
bpy.ops.render.render(animation=True)
