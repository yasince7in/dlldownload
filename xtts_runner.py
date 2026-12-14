#!/usr/bin/env python3
"""Optional XTTS v2 adapter. Requires a separately installed trusted model."""
import argparse
import math
import os
import sys
from pathlib import Path

def run(text, reference, output, pace, model_dir, device="cpu"):
    if not text.strip() or not math.isfinite(pace) or not 0.7<=pace<=1.4:
        raise ValueError("Invalid dialogue or pace")
    root=Path(model_dir).resolve(strict=True)
    reference=Path(reference).resolve(strict=True)
    output=Path(output)
    if output.exists(): raise FileExistsError(output)
    if device not in ("cpu","cuda"): raise ValueError("Invalid device")
    from TTS.tts.configs.xtts_config import XttsConfig
    from TTS.tts.models.xtts import Xtts
    import soundfile
    config=XttsConfig()
    config.load_json(str(root/"config.json"))
    model=Xtts.init_from_config(config)
    model.load_checkpoint(config,checkpoint_dir=str(root),eval=True)
    model.to(device)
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
    run(sys.stdin.read(16001),a.reference,a.output,a.pace,os.environ["NOVA_XTTS_MODEL"],os.environ.get("NOVA_XTTS_DEVICE","cpu"))

if __name__=="__main__": main()
