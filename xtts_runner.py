#!/usr/bin/env python3
"""Optional XTTS v2 adapter. Requires a separately installed trusted model."""
import argparse
import json
from functools import lru_cache
import math
import os
import sys
from pathlib import Path

def select_device(device, cuda_available):
    if device not in ("auto","cpu","cuda"):
        raise ValueError("Invalid device")
    if device=="cuda" and not cuda_available:
        raise RuntimeError("CUDA requested but unavailable in PyTorch")
    return ("cuda" if cuda_available else "cpu") if device=="auto" else device

@lru_cache(maxsize=1)
def load_model(root, device):
    from TTS.tts.configs.xtts_config import XttsConfig
    from TTS.tts.models.xtts import Xtts
    config=XttsConfig()
    config.load_json(str(root/"config.json"))
    model=Xtts.init_from_config(config)
    model.load_checkpoint(config,checkpoint_dir=str(root),eval=True)
    model.to(device)
    return model

def run(text, reference, output, pace, model_dir, device="cpu"):
    if not text.strip() or len(text)>16000 or not math.isfinite(pace) or not 0.7<=pace<=1.4:
        raise ValueError("Invalid dialogue or pace")
    root=Path(model_dir).resolve(strict=True)
    for name in ("config.json","model.pth","vocab.json"):
        if not (root/name).is_file(): raise ValueError("Missing XTTS asset: "+name)
    reference=Path(reference).resolve(strict=True)
    output=Path(output)
    if output.exists(): raise FileExistsError(output)
    if device not in ("auto","cpu","cuda"): raise ValueError("Invalid device")
    import torch
    device=select_device(device,torch.cuda.is_available())
    import soundfile
    model=load_model(root,device)
    conditioning,speaker=model.get_conditioning_latents(audio_path=[str(reference)])
    result=model.inference(text,"tr",conditioning,speaker,speed=pace,enable_text_splitting=True)
    soundfile.write(str(output),result["wav"],24000,subtype="PCM_16")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--pace",type=float,default=1)
    p.add_argument("--emotion",default="neutral")
    a=p.parse_args()
    if a.emotion!="neutral":
        print("XTTS adapter does not guarantee emotion control",file=sys.stderr)
    if not os.environ.get("NOVA_XTTS_MODEL"): p.error("Set NOVA_XTTS_MODEL to the local model directory")
    run(sys.stdin.read(16001),a.reference,a.output,a.pace,os.environ["NOVA_XTTS_MODEL"],os.environ.get("NOVA_XTTS_DEVICE","auto"))

def batch(items, model_dir, device="auto", render=run):
    if not isinstance(items,list) or not 1<=len(items)<=100:
        raise ValueError("Expected 1 to 100 speech jobs")
    results=[]
    for item in items:
        try:
            render(item["text"],item["reference"],item["output"],item.get("pace",1),model_dir,device)
            results.append({"ok":True,"output":item["output"]})
        except Exception as exc:
            results.append({"ok":False,"error":str(exc)})
    return results

if __name__=="__main__":
    if sys.argv[1:2]==["--batch"]:
        if len(sys.argv)!=3: raise SystemExit("Usage: --batch manifest.json")
        items=json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        results=batch(items,os.environ["NOVA_XTTS_MODEL"],os.environ.get("NOVA_XTTS_DEVICE","auto"))
        print(json.dumps(results,ensure_ascii=False))
        raise SystemExit(0 if all(x["ok"] for x in results) else 1)
    main()
