import argparse
import json
from pathlib import Path
from urllib.request import urlopen
from nova_model_registry import resolve
from nova_model_installer import install, install_with_retry

REPO="Comfy-Org/Wan_2.2_ComfyUI_Repackaged"
FILES={"diffusion_models/wan2.2_ti2v_5B_fp16.safetensors","vae/wan2.2_vae.safetensors","text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors"}
WORKFLOW="https://raw.githubusercontent.com/Comfy-Org/workflow_templates/refs/heads/main/templates/video_wan2_2_5B_ti2v.json"

def setup(root,resumable=False,progress=None):
    root=Path(root)
    with urlopen("https://huggingface.co/api/models/"+REPO,timeout=60) as response:
        revision=json.load(response)["sha"]
    encoder_repo="Comfy-Org/Wan_2.1_ComfyUI_repackaged"
    with urlopen("https://huggingface.co/api/models/"+encoder_repo,timeout=60) as response:
        encoder_revision=json.load(response)["sha"]
    assets=[resolve(encoder_repo if name.startswith("text_encoders/") else REPO,encoder_revision if name.startswith("text_encoders/") else revision,"split_files/"+name,"models/"+name) for name in sorted(FILES)]
    print("Total model bytes:",sum(a["size"] for a in assets),flush=True)
    total=sum(a["size"] for a in assets)
    completed=0
    for index, asset in enumerate(assets,1):
        def report(event):
            if progress is not None:
                try:
                    progress({**event,"index":index,"count":len(assets),
                              "overall_bytes":completed+event["bytes"],"overall_total":total})
                except Exception:
                    pass
        if resumable or progress is not None:
            result=install_with_retry(root,asset,progress=report)
        else:
            result=install(root,asset)
        completed+=asset["size"]
        print(result,flush=True)
    with urlopen(WORKFLOW,timeout=60) as response:
        workflow=json.load(response)
    if not isinstance(workflow.get("nodes"),list): raise ValueError("Invalid UI workflow")
    dest=root/"user/default/workflows/Nova-Wan22.json"
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(workflow),encoding="utf-8")
    (root/"nova-wan-model-lock.json").write_text(json.dumps({"revision":revision,"assets":assets},indent=2),encoding="utf-8")
    print("Open this workflow in ComfyUI:",dest)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("comfy_root",type=Path)
    p.add_argument('--resume-downloads',action='store_true')
    args=p.parse_args()
    setup(args.comfy_root,resumable=args.resume_downloads)
