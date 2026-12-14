"""Two-character integration fixture using synthetic PCM, not human speech."""
import sys
import math
import wave
import struct
import json
import os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
from animation_character_integration import apply_scene

def main():
    folder=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    folder.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    profile_path=os.environ.get("NOVA_VOICE_PROFILES")
    profiles=json.loads(Path(profile_path).read_text(encoding="utf-8")) if profile_path else None
    actors={}
    cameras={}
    cues=[]
    def sphere(name,pos,scale,color):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=pos)
        obj=bpy.context.object
        obj.name=name
        obj.scale=scale
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(*color,1)
        obj.data.materials.append(mat)
        for p in obj.data.polygons:p.use_smooth=True
        return obj
    def camera(name,pos,target):
        bpy.ops.object.camera_add(location=pos)
        obj=bpy.context.object
        obj.name=name
        obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
        return obj
    for i,name in enumerate(("Riza","Saban")):
        x=(i*2-1)*.85
        sphere(name+"Body",(x,0,.8),(.36,.25,.65),(.1,.3+i*.2,.5))
        sphere(name+"Head",(x,0,1.65),(.32,.29,.36),(.8,.52,.32))
        for side in (-1,1):
            sphere(name+"Eye",(x+side*.11,-.26,1.74),(.055,.035,.06),(.9,.9,.9))
        mouth=sphere(name+"Mouth",(x,-.275,1.52),(.12,.04,.035),(.15,.025,.025))
        mouth.shape_key_add(name="Basis")
        jaw=mouth.shape_key_add(name="JawOpen")
        for v in jaw.data:v.co.z*=3
        mouth.shape_key_add(name="Blink")
        actors[name]={"mesh":mouth.name}
        cameras[name]=camera(name+"Camera",(x,-4,2),(x,0,1.3))
        audio=folder/(name+".wav")
        with wave.open(str(audio),"wb") as w:
            w.setparams((1,2,16000,0,"NONE","not compressed"))
            w.writeframes(b"".join(struct.pack("<h",int(10000*abs(math.sin(j/16000*math.pi*4))*math.sin(j/16000*math.pi*2*(180+i*50)))) for j in range(16000)))
        cues.append({"character":name,"file":str(audio),"start":i*1.2,"end":i*1.2+1,"gain":1})
    if profiles:
        from animation_dialogue import build_dialogue
        timeline=build_dialogue([{"character":"Riza","text":"Şaban, hazır mısın?","pause":0.25},{"character":"Saban","text":"Hazırım Rıza, başlayalım.","pause":0}],profiles,folder/"speech")
        cues=timeline["cues"]
    duration=math.ceil(max(2.5,cues[-1]["end"]+.3)*16)/16
    cameras["wide"]=camera("Wide",(0,-6,2.5),(0,0,1.2))
    bpy.ops.object.light_add(type="AREA",location=(0,-3,4))
    bpy.context.object.data.energy=700
    bpy.context.object.data.size=5
    result=apply_scene(bpy,cues,actors,cameras,duration,16)
    assert len(result["shots"])==2
    scene.frame_set(5)
    if not profiles: assert bpy.data.objects[actors["Riza"]["mesh"]].data.shape_keys.key_blocks["JawOpen"].value>0
    scene.frame_set(round(cues[1]["start"]*16)+1)
    assert scene.camera==cameras["Saban"]
    scene.render.engine="CYCLES"
    scene.cycles.samples=4
    scene.render.resolution_x=320
    scene.render.resolution_y=180
    scene.render.resolution_percentage=100
    scene.render.fps=16
    scene.frame_start=1
    scene.frame_end=round(duration*16)
    scene.render.image_settings.file_format="FFMPEG"
    scene.render.ffmpeg.format="MPEG4"
    scene.render.ffmpeg.codec="H264"
    scene.render.filepath=str(folder/"silent.mp4")
    scene.render.use_file_extension=False
    bpy.ops.render.render(animation=True)
    from animation_audio import mux
    mux(folder/"silent.mp4",folder/"first-film.mp4",cues,duration)
if __name__=="__main__":main()
