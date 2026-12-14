import argparse
import json
from pathlib import Path
from nova_model_registry import resolve
from nova_model_installer import install

def main():
    p=argparse.ArgumentParser()
    p.add_argument("manifest",type=Path)
    p.add_argument("--comfy-root",type=Path,required=True)
    args=p.parse_args()
    entries=json.loads(args.manifest.read_text(encoding="utf-8"))["models"]
    if not entries: raise ValueError("No models configured")
    assets=[resolve(e["repo"],e["revision"],e["filename"],e["destination"]) for e in entries]
    for asset in assets:
        if not asset["path"].startswith("models/"): raise ValueError("Model destination required")
    for asset in assets:
        print(json.dumps(install(args.comfy_root,asset)),flush=True)
if __name__=="__main__": main()
