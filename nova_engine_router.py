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

def generator(engine,reference=None,blender="blender",width=640,height=384,auto_quality=False,character_references=None,environment_memory=None,quality_mode="balanced",release=None):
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
        generate.last_render=None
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
        speaker=scene.get("speaker")
        if speaker and character_references and speaker in character_references and not scene.get("continuity",True):
            source=character_references[speaker]
        if previous and scene.get("continuity",True):
            source=work/"previous.png"
            final_frame(previous,source)
        if environment_memory and not scene.get("continuity",True):
            remembered=environment_memory.reference(scene)
            if remembered:source=remembered
        if scene.get("original_reference"):
            source=(character_references or {}).get(speaker) or reference
        name=upload_reference(engine,source) if source else None
        prompt=f'{scene["visual"]}. Camera: {scene["camera"]}. Lighting: {scene["lighting"]}'
        if scene.get("environment_anchor"):prompt+=". Preserve the same setting, decor and lighting described here: "+scene["environment_anchor"]
        if speaker:prompt+=f". Single speaking subject: {speaker}. Close-up, natural facial expression and gestures; other characters off camera."
        if feedback:prompt+=". Correct these defects: "+feedback
        seed=secrets.randbits(32)
        def render(w,h):
            workflow=graph(prompt,reference=name,width=w,height=h,frames=frames,seed=seed)
            return engine.generate(compatible_graph(engine,workflow),work/"clip.mp4",timeout=7200)
        if auto_quality:
            from nova_gpu_manager import render_with_fallback
            from nova_gpu import detect
            from nova_hardware_memory import HardwareMemory
            import json
            devices=detect()
            hardware=json.dumps([(d["name"],d["total_mib"]) for d in devices])
            if not devices:return render_with_fallback(render,devices=devices,history=[],mode=quality_mode,release=release)
            try:
                memory=HardwareMemory(Path.home()/"NovaVideos"/"hardware.sqlite3")
                history=memory.profiles(hardware,"wan2.2-ti2v-5b")
                quality={(r["width"],r["height"]):r for r in memory.quality_profiles(hardware,"wan2.2-ti2v-5b")}
                history=[{**r,**quality.get((r["width"],r["height"]),{})} for r in history]
            except Exception:
                import logging
                logging.getLogger(__name__).exception("Hardware memory unavailable")
                return render_with_fallback(render,devices=devices,history=[],mode=quality_mode,release=release)
            def observe(event):
                if event["outcome"]=="rendered":
                    generate.last_render=(memory,hardware,"wan2.2-ti2v-5b",event["width"],event["height"])
                memory.record(hardware,"wan2.2-ti2v-5b",event)
            return render_with_fallback(render,devices=devices,history=history,mode=quality_mode,observe=observe,release=release)
        return render(width,height)
    generate.last_render=None
    return generate
