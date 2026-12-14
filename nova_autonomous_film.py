import argparse,json
from pathlib import Path
from functools import partial
from nova_ai_video import VideoEngine
from nova_engine_router import generator
from nova_review import review
from nova_autopilot import run
from nova_production import assemble

def produce(plan,folder,review_model,reference=None):
    for scene in plan["scenes"]:
        if scene.get("dialogue"):raise ValueError("Autonomous dialogue integration is not ready")
        if not 1<=scene["seconds"]<=5:raise ValueError("Split scenes into 1–5 second clips")
    engine=VideoEngine()
    return run(plan,folder,generator(engine,reference),partial(review,model=review_model),assemble)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("plan",type=Path)
    p.add_argument("folder",type=Path)
    p.add_argument("--review-model",required=True)
    p.add_argument("--reference",type=Path)
    a=p.parse_args()
    print(produce(json.loads(a.plan.read_text(encoding="utf-8")),a.folder,a.review_model,a.reference))
