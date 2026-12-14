from pathlib import Path
import re

def segment(frames, output, checkpoint, config, box, device="cuda"):
    """SAM2 requires local installation and matching checkpoint/config.
    Frames must be sequential JPEGs; box is first-frame xyxy in pixels.
    """
    import numpy as np
    from PIL import Image
    from sam2.build_sam import build_sam2_video_predictor
    frames,output,checkpoint=map(Path,(frames,output,checkpoint))
    files=sorted(frames.glob("*.jpg"),key=lambda p:int(p.stem))
    if not files or any(not re.fullmatch(r"\d+",p.stem) for p in files):
        raise ValueError("Numbered JPEG frames required")
    if [int(p.stem) for p in files]!=list(range(len(files))):
        raise ValueError("Frames must start at zero and be contiguous")
    if not checkpoint.is_file():raise ValueError("Local checkpoint required")
    if output.exists() and any(output.iterdir()):raise ValueError("Output must be empty")
    output.mkdir(parents=True,exist_ok=True)
    with Image.open(files[0]) as im:w,h=im.size
    x1,y1,x2,y2=map(float,box)
    if not (0<=x1<x2<=w and 0<=y1<y2<=h):raise ValueError("Invalid first-frame box")
    predictor=build_sam2_video_predictor(config,str(checkpoint),device=device)
    import torch
    seen=set()
    with torch.inference_mode():
        state=predictor.init_state(video_path=str(frames))
        predictor.add_new_points_or_box(inference_state=state,frame_idx=0,obj_id=1,box=np.array([x1,y1,x2,y2],dtype=np.float32))
        for index,ids,logits in predictor.propagate_in_video(state):
            if 1 not in ids:raise RuntimeError("Missing tracked object")
            mask=(logits[ids.index(1)]>0).detach().cpu().numpy().squeeze()
            if mask.shape!=(h,w):raise RuntimeError("Unexpected mask dimensions")
            Image.fromarray(mask.astype(np.uint8)*255).save(output/f"mask_{index:06d}.png")
            seen.add(index)
    if seen!=set(range(len(files))):raise RuntimeError("Incomplete mask sequence")
    return output
