import shutil,secrets
from pathlib import Path

def route(scene,available):
    kind=scene.get("kind","cinematic")
    if kind=="fire_asset":
        if scene.get("dialogue"):raise ValueError("Fire asset cannot speak")
        if not available.get("blender_fire"):raise RuntimeError("Blender fire engine unavailable")
        return "blender_fire"
    if kind!="cinematic":raise ValueError("Unsupported scene kind")
    if not available.get("wan"):raise RuntimeError("Wan video engine unavailable")
    return "wan"

def generator(engine,reference=None,blender="blender",width=640,height=384):
    from nova_wan_generate import graph,compatible_graph
    from nova_production import upload_reference
    from nova_scene_continuity import final_frame
    available={"wan":False,"blender_fire":bool(shutil.which(blender))}
    try:
        compatible_graph(engine,graph("Readiness check",width=width,height=height))
        available["wan"]=True
    except (OSError,ValueError,RuntimeError):
        pass
    def generate(scene,work,previous,feedback):
        work=Path(work)
        selected=route(scene,available)
        if selected=="blender_fire":
            if abs(scene.get("seconds",3)-3)>.1:raise ValueError("Fire adapter supports three seconds")
            from nova_fire_render import render
            return render(work/"clip.mp4",blender=blender)[0]
        seconds=scene["seconds"]
        if not 1<=seconds<=5:raise ValueError("Current Wan adapter supports 1–5 seconds per clip")
        frames=min(121,max(5,round((seconds*24-1)/4)*4+1))
        source=reference
        if previous and scene.get("continuity",True):
            source=work/"previous.png"
            final_frame(previous,source)
        name=upload_reference(engine,source) if source else None
        prompt=f'{scene["visual"]}. Camera: {scene["camera"]}. Lighting: {scene["lighting"]}'
        if feedback:prompt+=". Correct these defects: "+feedback
        workflow=graph(prompt,reference=name,width=width,height=height,frames=frames,seed=secrets.randbits(32))
        return engine.generate(compatible_graph(engine,workflow),work/"clip.mp4",timeout=7200)
    return generate
