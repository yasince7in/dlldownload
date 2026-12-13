"""Queue scene prompts from a Nova plan using a trusted local ComfyUI workflow."""
import argparse
import json
from pathlib import Path
from comfy_adapter import submit
from job_status import status

def queue(plan_path, workflow_path, node, journal_path):
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))
    workflow = json.loads(Path(workflow_path).read_text(encoding="utf-8"))
    scenes = plan.get("scenes", [])
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 100:
        raise ValueError("Expected 1–100 scenes")
    ids = [s["id"] for s in scenes]
    if len(set(ids)) != len(ids) or not all(isinstance(s["prompt"], str) and s["prompt"].strip() for s in scenes):
        raise ValueError("Invalid scene identifiers or prompts")
    # Exclusive creation prevents accidental reuse of an existing journal.
    with Path(journal_path).open("x", encoding="utf-8") as journal:
        for scene in scenes:
            journal.write(json.dumps({"scene_id": scene["id"], "state": "submitting"}) + "\n")
            journal.flush()
            result = submit(workflow, node, scene["prompt"])
            journal.write(json.dumps({"scene_id": scene["id"], "job_id": result["prompt_id"]}) + "\n")
            journal.flush()

def inspect(journal_path):
    with Path(journal_path).open(encoding="utf-8") as journal:
        for line in journal:
            item = json.loads(line)
            if "job_id" in item:
                print(json.dumps({"scene_id": item["scene_id"], **status(item["job_id"])}))

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    q = sub.add_parser("queue")
    q.add_argument("plan")
    q.add_argument("workflow")
    q.add_argument("--node", required=True)
    q.add_argument("--journal", required=True)
    s = sub.add_parser("status")
    s.add_argument("journal")
    a = p.parse_args()
    if a.command == "queue":
        queue(a.plan, a.workflow, a.node, a.journal)
    else:
        inspect(a.journal)
