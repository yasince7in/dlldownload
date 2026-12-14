"""Render a trusted authored Blender scene to PNG frames using Cycles."""
import argparse
from pathlib import Path

def configure(scene,width=1920,height=1080,samples=64):
    if (width,height) not in ((1280,720),(1920,1080),(3840,2160)):
        raise ValueError("Unsupported resolution")
    if type(samples) is not int or not 16<=samples<=512:
        raise ValueError("Invalid sample count")
    if scene.camera is None: raise ValueError("Scene requires an authored camera")
    scene.render.engine="CYCLES"
    scene.cycles.samples=samples
    scene.cycles.use_denoising=True
    scene.render.resolution_x=width
    scene.render.resolution_y=height
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.view_settings.view_transform="AgX"

def main():
    import bpy
    import sys
    p=argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("output")
    p.add_argument("--height",type=int,choices=(720,1080,2160),default=1080)
    p.add_argument("--samples",type=int,default=64)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    source=Path(a.source).resolve(strict=True)
    output=Path(a.output).resolve()
    if source.suffix!=".blend": raise ValueError("Expected Blender scene")
    output.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False)
    scene=bpy.context.scene
    configure(scene,a.height*16//9,a.height,a.samples)
    scene.render.filepath=str(output/"frame_")
    bpy.ops.render.render(animation=True)

if __name__=="__main__": main()
