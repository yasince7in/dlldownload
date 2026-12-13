"""Inspect a ComfyUI job without downloading or executing outputs."""
import argparse
import json
import uuid
from comfy_adapter import request

def status(job_id):
    job_id = str(uuid.UUID(job_id))
    history = request("/history/" + job_id)
    record = history.get(job_id)
    if record is None:
        return {"job_id": job_id, "state": "not_in_history"}
    state = record.get("status", {})
    return {"job_id": job_id, "state": state.get("status_str", "unknown"),
            "completed": state.get("completed", False),
            "outputs": record.get("outputs", {})}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("job_id")
    print(json.dumps(status(p.parse_args().job_id), indent=2))
