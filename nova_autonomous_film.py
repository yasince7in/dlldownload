import argparse,json
from pathlib import Path
from functools import partial
from nova_ai_video import VideoEngine
from nova_engine_router import generator
from nova_review import review
from nova_autopilot import run
from nova_audio_assembly import assemble

def repair_voice_profiles(profiles,attempt):
    """Vary pacing without changing the pinned model or speaker identity."""
    factor=(1.10,0.92,1.18)[min(max(attempt,0),2)]
    return {name:{**profile,"length_scale":min(2.0,max(0.5,profile.get("length_scale",1.0)*factor))} for name,profile in profiles.items()}

def produce(plan,folder,review_model,reference=None,memory_path=None,voices=None,whisper_model=None,piper='piper',lipsync_config=None,manage_resources=False,character_references=None,quality_mode="balanced",experimental_lip_repair=None):
    if quality_mode not in ("fast","balanced","cinema"):raise ValueError("Unknown quality mode")
    for scene in plan["scenes"]:
        if scene.get("dialogue") and not voices:raise ValueError("Voice profiles required")
        if not 1<=scene["seconds"]<=150:raise ValueError("Invalid scene duration")
    from copy import deepcopy
    from animation_dialogue import build_dialogue
    from animation_audio import mux
    from nova_spoken_film import duration
    from nova_voice_lock import profile
    plan=deepcopy(plan)
    folder=Path(folder)
    if (folder/"progress.json").exists():raise ValueError("Use a new production folder")
    speech=None
    if whisper_model:
        from nova_speech_review import SpeechReviewer
        speech=SpeechReviewer(whisper_model)
    profiles={name:profile(Path.home()/"NovaVideos"/"voices",key) for name,key in (voices or {}).items()}
    from nova_scene_split import split
    plan=split(plan,profiles,folder/"split_cache",piper=piper)
    from nova_cinematic import plan_dialogue,lock_environment
    plan=lock_environment(plan_dialogue(plan))
    timelines={}
    for i,scene in enumerate(plan["scenes"]):
        scene["shot_index"]=i
        if scene.get("dialogue"):
            timeline=build_dialogue(scene["dialogue"],profiles,folder/"voice_cache"/str(i),piper=piper)
            scene["seconds"]=max(scene["seconds"],timeline["duration"]+.15)
            if scene["seconds"]>5:raise ValueError(f"Scene {i+1}: split dialogue into shorter scenes")
            timelines[scene["shot_index"]]=timeline
    engine=VideoEngine()
    resources=None
    if manage_resources:
        from nova_resources import Resources
        resources=Resources(engine)
    sync=None
    if lipsync_config:
        from nova_lipsync_local import configured_sync
        sync=configured_sync(engine,lipsync_config)
    raw_clips={}
    def attach(scene,clip,work,timeline):
        seconds=duration(clip)
        if timeline['duration']>seconds:raise ValueError('Speech exceeds generated clip')
        if sync:
            if len(timeline['cues'])!=1:raise ValueError('Lip sync requires single speaker shot')
            clip=sync(clip,Path(timeline['cues'][0]['file']),work/'synced.mp4')
            if abs(duration(clip)-seconds)>.1:raise ValueError('Lip sync changed duration')
        return mux(clip,work/'spoken.mp4',timeline['cues'],seconds)
    from nova_memory import Memory
    memory=Memory(memory_path or Path.home()/"NovaVideos"/"experience.sqlite3")
    from nova_environment_memory import EnvironmentMemory
    environment=EnvironmentMemory(folder/"environment_memory")
    generate=generator(engine,reference,auto_quality=True,character_references=character_references,environment_memory=environment,quality_mode=quality_mode,release=resources.release_video if resources else None)
    def scope(scene):
        return "blender_fire" if scene.get("kind")=="fire_asset" else "wan"
    def remembered_generate(scene,work,previous,feedback):
        lessons=memory.lessons(scope(scene),review_model,scene.get("kind","cinematic"))
        guidance="; ".join(lessons)[:2000]
        clip=generate(scene,work,previous,(feedback+"; Prior reviewer suggestions, apply only if relevant: "+guidance) if guidance else feedback)
        if scene["shot_index"] in timelines:
            raw_clips[scene["shot_index"]]=clip
            return attach(scene,clip,work,timelines[scene["shot_index"]])
        return clip
    def assess(scene,clip,previous):
        if resources:resources.release_video()
        try:
            verdict=review(scene,clip,previous,model=review_model,speech_reviewer=speech,reference=(character_references or {}).get(scene.get('speaker')) or environment.anchor(scene) or environment.reference(scene))
        finally:
            if resources:resources.release_language(review_model)
        timing=verdict.get("speech") or {}
        intervals=timing.get("speech_intervals",[])
        timeline=timelines.get(scene["shot_index"])
        if timeline and intervals:
            timing["timing_metrics"]={"planned_start":timeline["cues"][0]["start"],"planned_end":timeline["duration"],"observed_start":min(s["start"] for s in intervals),"observed_end":max(s["end"] for s in intervals)}
            metrics=timing["timing_metrics"]
            metrics["start_offset"]=round(metrics["observed_start"]-metrics["planned_start"],3)
            metrics["end_offset"]=round(metrics["observed_end"]-metrics["planned_end"],3)
        import os
        landmark_model=os.environ.get("NOVA_FACE_LANDMARK_MODEL")
        if intervals and landmark_model:
            try:
                from nova_face_landmarks import extract
                from nova_av_alignment import measure
                verdict["av_alignment"]=measure(extract(clip,landmark_model),[(s["start"],s["end"]) for s in intervals])
            except Exception as exc:
                verdict["av_alignment"]={"status":"unknown","reason":type(exc).__name__}
        elif scene.get("dialogue"):
            verdict["av_alignment"]={"status":"unknown","reason":"Missing speech evidence or local landmark model"}
        return verdict
    def remembered_review(scene,clip,previous):
        verdict=assess(scene,clip,previous)
        import os
        timeline=timelines.get(scene["shot_index"])
        if (experimental_lip_repair if experimental_lip_repair is not None else os.environ.get("NOVA_EXPERIMENTAL_LIP_REPAIR")=="1") and sync and timeline and len(timeline["cues"])==1 and verdict.get("accepted"):
            from nova_lip_repair import score,trial
            baseline=score(verdict.get("av_alignment",{}))
            if baseline is not None and baseline<0.2:
                try:
                    def render_candidate(source,target):
                        synced=sync(source,Path(timeline["cues"][0]["file"]),target.parent/"synced.mp4")
                        seconds=duration(source)
                        if abs(duration(synced)-seconds)>.1:raise ValueError("Repair changed duration")
                        mux(synced,target,timeline["cues"],seconds)
                    result=trial(clip,verdict,render_candidate,lambda candidate:assess(scene,candidate,previous))
                    verdict["lip_repair"]={"status":"candidate_available","path":str(result[0]),"alignment":result[1].get("av_alignment")} if result else {"status":"original_retained"}
                except Exception as exc:
                    verdict["lip_repair"]={"status":"failed","reason":type(exc).__name__}
        render_profile=getattr(generate,"last_render",None)
        checks=verdict.get("checks",{})
        from nova_visual_inspector import CHECKS
        if render_profile and set(checks)==set(CHECKS):
            generate.last_render=None
            if "fail" in checks.values() or all(v=="pass" for v in checks.values()):
                try:
                    hardware_memory,hardware,model,width,height=render_profile
                    hardware_memory.record_quality(hardware,model,width,height,"fail" not in checks.values(),checks)
                except Exception:
                    import logging
                    logging.getLogger(__name__).exception("Quality memory unavailable")
        if verdict["accepted"] and all(checks.get(k)=="pass" for k in ("identity","wardrobe","environment")):environment.remember(scene,clip)
        memory.record(scope(scene),review_model,scene,verdict)
        return verdict
    repair_attempts={}
    def repair(scene,work,clip,verdict):
        if verdict.get("failure_kind") not in ("audio","speech") or not scene.get("dialogue"):
            return None
        index=scene["shot_index"]
        attempt=repair_attempts.get(index,0)
        repair_attempts[index]=attempt+1
        settings=repair_voice_profiles(profiles,attempt) if verdict.get("failure_kind")=="speech" else profiles
        timeline=build_dialogue(scene["dialogue"],settings,work/"fresh_voice",piper=piper)
        seconds=duration(clip)
        if timeline["duration"]>seconds:
            return None
        timelines[scene["shot_index"]]=timeline
        return attach(scene,raw_clips[scene["shot_index"]],work,timeline)
    from nova_adaptive_learning import Learning
    learning=Learning(memory.path)
    return run(plan,folder,remembered_generate,remembered_review,assemble,repair=repair,learning=learning,review_model=review_model)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("plan",type=Path)
    p.add_argument("folder",type=Path)
    p.add_argument("--review-model",required=True)
    p.add_argument("--reference",type=Path)
    p.add_argument("--voices",type=Path,help="JSON mapping character names to voice profile IDs")
    p.add_argument("--whisper-model",type=Path)
    p.add_argument("--piper",default="piper")
    p.add_argument("--lipsync-config",type=Path)
    p.add_argument("--manage-resources",action="store_true")
    p.add_argument("--quality-mode",choices=("fast","balanced","cinema"),default="balanced")
    a=p.parse_args()
    print(produce(json.loads(a.plan.read_text(encoding="utf-8")),a.folder,a.review_model,a.reference,voices=json.loads(a.voices.read_text(encoding="utf-8")) if a.voices else None,whisper_model=a.whisper_model,piper=a.piper,lipsync_config=a.lipsync_config,manage_resources=a.manage_resources,quality_mode=a.quality_mode))
