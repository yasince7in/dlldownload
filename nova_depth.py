from pathlib import Path

def estimate(frames, output, model_dir, device="cuda"):
    import numpy as np
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    frames,output,model_dir=map(Path,(frames,output,model_dir))
    files=sorted(frames.glob("*.jpg"))
    if not files or not model_dir.is_dir():raise ValueError("Local model and JPEG frames required")
    if any(not p.stem.isdecimal() for p in files):raise ValueError("Numbered frames required")
    files.sort(key=lambda p:int(p.stem))
    if [int(p.stem) for p in files]!=list(range(len(files))):raise ValueError("Noncontiguous frames")
    if output.exists() and any(output.iterdir()):raise ValueError("Output must be empty")
    output.mkdir(parents=True,exist_ok=True)
    processor=AutoImageProcessor.from_pretrained(str(model_dir),local_files_only=True,trust_remote_code=False)
    model=AutoModelForDepthEstimation.from_pretrained(str(model_dir),local_files_only=True,trust_remote_code=False).to(device).eval()
    # Shared normalization anchored to first frame; relative depth is not metric.
    limits=None
    with torch.inference_mode():
        for i,p in enumerate(files):
            with Image.open(p) as im: image=im.convert("RGB")
            inputs=processor(images=image,return_tensors="pt").to(device)
            depth=model(**inputs).predicted_depth
            depth=torch.nn.functional.interpolate(depth.unsqueeze(1),size=(image.height,image.width),mode="bicubic",align_corners=False)[0,0].cpu().numpy()
            if not np.isfinite(depth).all():raise RuntimeError("Invalid depth prediction")
            if limits is None:
                lo,hi=np.percentile(depth,[1,99]);limits=(float(lo),float(hi))
                if hi-lo<1e-8:raise RuntimeError("Degenerate depth prediction")
            lo,hi=limits
            encoded=np.round(np.clip((depth-lo)/(hi-lo),0,1)*65535).astype(np.uint16)
            Image.fromarray(encoded).save(output/f"depth_{i:06d}.png")
    return output
