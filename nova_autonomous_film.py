import argparse,json
from pathlib import Path
from functools import partial
from nova_ai_video import VideoEngine
from nova_engine_router import generator
from nova_review import review
from nova_autopilot import run
from nova_production import assemble

def produce(plan,folder,review_model,reference=None,memory_path=None):
    for scene in plan["scenes"]:
        if scene.get("dialogue"):raise ValueError("Autonomous dialogue integration is not ready")
        if not 1<=scene["seconds"]<=5:raise ValueError("Split scenes into 1–5 second clips")
    engine=VideoEngine()
    from nova_memory import Memory
    memory=Memory(memory_path or Path.home()/"NovaVideos"/"experience.sqlite3")
    generate=generator(engine,reference)
    def scope(scene):
        return "blender_fire" if scene.get("kind")=="fire_asset" else "wan"
    def remembered_generate(scene,work,previous,feedback):
        lessons=memory.lessons(scope(scene),review_model,scene.get("kind","cinematic"))
        guidance="; ".join(lessons)[:2000]
        return generate(scene,work,previous,(feedback+"; Prior reviewer suggestions, apply only if relevant: "+guidance) if guidance else feedback)
    def remembered_review(scene,clip,previous):
        verdict=review(scene,clip,previous,model=review_model)
        memory.record(scope(scene),review_model,scene,verdict)
        return verdict
    return run(plan,folder,remembered_generate,remembered_review,assemble)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("plan",type=Path)
    p.add_argument("folder",type=Path)
    p.add_argument("--review-model",required=True)
    p.add_argument("--reference",type=Path)
    a=p.parse_args()
    print(produce(json.loads(a.plan.read_text(encoding="utf-8")),a.folder,a.review_model,a.reference))
