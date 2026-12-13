"""Trusted ComfyUI workflow renderer for the local project pipeline."""
import argparse
import json
import os
import time
import shutil
import tempfile
from pathlib import Path
from comfy_adapter import submit
from job_status import status

def render(workflow, node, prompt, output, output_root, output_node, timeout=3600):
    root = Path(output_root).resolve(strict=True)
    target = Path(output).resolve()
    if target.exists() or target.suffix.lower() != ".mp4":
        raise ValueError("Choose a new MP4 output")
    job = submit(workflow, node, prompt)["prompt_id"]
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        report = status(job)
        if report.get("state") in ("error", "failed"):
            raise RuntimeError("ComfyUI job failed: " + job)
        if report.get("completed") is True:
            if report.get("state") != "success":
                raise RuntimeError("Unexpected completion status")
            entry = report["outputs"].get(output_node, {})
            candidates = []
            for group in ("gifs", "videos", "images"):
                for item in entry.get(group, []):
                    if item.get("type") != "output":
                        continue
                    path = (root / item.get("subfolder", "") / item["filename"]).resolve(strict=True)
                    if not path.is_relative_to(root):
                        raise ValueError("Output escaped configured directory")
                    if path.suffix.lower() == ".mp4" and path.is_file():
                        candidates.append(path)
            if len(candidates) != 1:
                raise RuntimeError("Expected exactly one MP4 in selected output node")
            with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as staged:
                temp = Path(staged.name)
                try:
                    with candidates[0].open("rb") as src:
                        shutil.copyfileobj(src, staged)
                    staged.close()
                    os.link(temp, target)
                finally:
                    temp.unlink(missing_ok=True)
            return target
        time.sleep(2)
    raise TimeoutError("ComfyUI job timed out: " + job)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("prompt", "reference", "output"):
        p.add_argument("--" + key, required=True)
    p.add_argument("--attempt", type=int, required=True)
    a = p.parse_args()
    config = json.loads(Path(os.environ["NOVA_COMFY_CONFIG"]).read_text(encoding="utf-8"))
    workflow = json.loads(Path(config["workflow"]).read_text(encoding="utf-8"))
    # The workflow must explicitly support a LoadImage reference node.
    ref = Path(a.reference).resolve(strict=True)
    input_root = Path(config["input_root"]).resolve(strict=True)
    if not ref.is_relative_to(input_root):
        raise ValueError("Reference must be inside ComfyUI input directory")
    node = workflow[config["reference_node"]]
    if node["class_type"] != "LoadImage":
        raise ValueError("Expected LoadImage reference node")
    node["inputs"]["image"] = ref.relative_to(input_root).as_posix()
    if "seed_node" in config:
        seed = workflow[config["seed_node"]]["inputs"]
        field = config.get("seed_field", "seed")
        if type(seed.get(field)) is not int:
            raise ValueError("Expected literal seed")
        seed[field] = (seed[field] + a.attempt - 1) % (2**63)
    print(render(workflow, config["prompt_node"], a.prompt, a.output, config["output_root"], config["output_node"]))

if __name__ == "__main__":
    main()
