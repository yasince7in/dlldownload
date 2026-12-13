"""Submit a user-supplied ComfyUI API-format workflow to a local server."""
import argparse
import json
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8188"
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def request(path, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data, headers={"Content-Type": "application/json"})
    with OPENER.open(req, timeout=30) as response:
        raw = response.read(4_000_001)
    if len(raw) > 4_000_000:
        raise ValueError("Response too large")
    return json.loads(raw)

def submit(workflow, node_id, prompt):
    if not isinstance(workflow, dict) or node_id not in workflow:
        raise ValueError("Select a valid workflow text node")
    node = workflow[node_id]
    if not isinstance(node, dict) or node.get("class_type") != "CLIPTextEncode":
        raise ValueError("Selected node must be CLIPTextEncode")
    inputs = node.get("inputs")
    if not isinstance(inputs, dict) or not isinstance(inputs.get("text"), str):
        raise ValueError("Selected node needs a literal text input")
    if not prompt.strip():
        raise ValueError("Prompt cannot be empty")
    workflow = json.loads(json.dumps(workflow))
    workflow[node_id]["inputs"]["text"] = prompt
    result = request("/prompt", {"prompt": workflow})
    if not isinstance(result, dict) or not result.get("prompt_id"):
        raise RuntimeError("ComfyUI did not return a job ID")
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("workflow", type=Path)
    p.add_argument("--node", required=True)
    p.add_argument("--prompt", required=True)
    a = p.parse_args()
    print(json.dumps(submit(json.loads(a.workflow.read_text(encoding="utf-8")), a.node, a.prompt), indent=2))
