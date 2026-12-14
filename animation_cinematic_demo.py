"""Standalone Blender 4.3 cinematic proof of concept."""
import bpy
import math
import argparse
import sys
from pathlib import Path
from mathutils import Vector

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("output")
    parser.add_argument("--quality",choices=["preview","720p","1080p"],default="preview")
    parser.add_argument("--duration",type=float,default=2)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    output=Path(args.output).resolve()
    width,height,samples,fps={"preview":(320,180,4,16),"720p":(1280,720,32,24),"1080p":(1920,1080,64,24)}[args.quality]
    if not math.isfinite(args.duration) or not 0.5<=args.duration<=120:
        raise ValueError("Invalid scene duration")
    frames=math.ceil(args.duration*fps)
    def tick(frame): return round((frame-1)*(frames-1)/31)+1
    if output.suffix.lower()!=".mp4" or output.exists():
        raise ValueError("Expected new MP4 output")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    def ball(name,location,scale,color):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=location)
        obj=bpy.context.object
        obj.name=name
        obj.scale=scale
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=(*color,1)
        mat.use_nodes=True
        shader=mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value=(*color,1)
        shader.inputs["Roughness"].default_value=0.48
        obj.data.materials.append(mat)
        for p in obj.data.polygons: p.use_smooth=True
        return obj
    root=bpy.data.objects.new("Actor",None)
    scene.collection.objects.link(root)
    for name,pos,scale,color in [
        ("Body",(0,0,1.2),(.35,.24,.55),(.06,.35,.5)),
        ("Head",(0,0,1.95),(.29,.26,.32),(.85,.58,.38)),
        ("Left leg",(-.18,0,.48),(.13,.14,.48),(.12,.15,.22)),
        ("Right leg",(.18,0,.48),(.13,.14,.48),(.12,.15,.22)),
        ("Left arm",(-.43,0,1.25),(.12,.13,.43),(.06,.35,.5)),
        ("Right arm",(.43,0,1.25),(.12,.13,.43),(.06,.35,.5))]:
        obj=ball(name,pos,scale,color)
        obj.parent=root
    for side in (-1,1):
        for name,pos,scale,color in [
            ("Eye", (side*.105,-.235,2.00),(.065,.035,.075),(.92,.92,.88)),
            ("Pupil",(side*.105,-.265,2.00),(.028,.015,.035),(.025,.035,.045)),
            ("Ear",(side*.28,0,1.95),(.065,.07,.105),(.85,.58,.38)),
            ("Shoe",(side*.18,-.08,.10),(.16,.24,.10),(.035,.045,.06))]:
            ball(name,pos,scale,color).parent=root
    ball("Nose",(0,-.255,1.94),(.055,.07,.065),(.85,.58,.38)).parent=root
    arm=bpy.data.objects["Right arm"]
    for frame,angle in [(1,0),(8,-1.1),(16,-.5),(24,-1.1),(32,0)]:
        arm.rotation_euler.y=angle
        arm.keyframe_insert(data_path="rotation_euler",frame=tick(frame))
    bpy.ops.mesh.primitive_plane_add(size=200)
    ground=bpy.context.object
    mat=bpy.data.materials.new("Stage")
    mat.diffuse_color=(.13,.17,.21,1)
    ground.data.materials.append(mat)
    bpy.ops.object.camera_add(location=(4,-7,3))
    cam=bpy.context.object
    scene.camera=cam
    cam.data.lens=48
    cam.data.dof.use_dof=True
    cam.data.dof.focus_distance=7
    cam.data.dof.aperture_fstop=5.6
    for frame,loc in [(1,(4,-7,3)),(32,(2,-6,2.7))]:
        cam.location=loc
        cam.rotation_euler=(Vector((0,0,1.1))-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.keyframe_insert(data_path="location",frame=tick(frame))
        cam.keyframe_insert(data_path="rotation_euler",frame=tick(frame))
    for loc,power,size in [((3,-4,5),900,4),((-3,1,4),650,3)]:
        bpy.ops.object.light_add(type="AREA",location=loc)
        light=bpy.context.object
        light.data.energy=power
        light.data.shape="DISK"
        light.data.size=size
        light.rotation_euler=(Vector((0,0,1))-light.location).to_track_quat("-Z","Y").to_euler()
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=samples
    scene.cycles.use_denoising=True
    scene.render.resolution_x=width
    scene.render.resolution_y=height
    scene.render.resolution_percentage=100
    scene.render.fps=fps
    scene.frame_start=1
    scene.frame_end=frames
    scene.render.image_settings.file_format="FFMPEG"
    scene.render.ffmpeg.format="MPEG4"
    scene.render.ffmpeg.codec="H264"
    scene.render.filepath=str(output)
    scene.render.use_file_extension=False
    bpy.ops.render.render(animation=True)
    assert output.stat().st_size>1024
    print("NOVA_CINEMATIC_OK",output)
if __name__=="__main__": main()
