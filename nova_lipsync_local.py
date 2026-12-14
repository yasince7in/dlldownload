import json
import shutil
import uuid
from pathlib import Path
from nova_lipsync import synchronize

def configured_sync(engine, config_path):
    config=json.loads(Path(config_path).read_text(encoding="utf-8"))
    root=Path(config["comfy_input"]).resolve(strict=True)
    if not root.is_dir():raise ValueError("ComfyUI input folder required")
    def run(video,audio,output):
        folder=root/("nova_sync_"+uuid.uuid4().hex)
        folder.mkdir()
        def stage(path):
            path=Path(path)
            if path.suffix.lower() not in (".mp4",".wav"):raise ValueError("Unsupported media")
            target=folder/(uuid.uuid4().hex+path.suffix.lower())
            shutil.copyfile(path,target)
            return target.relative_to(root).as_posix()
        try:
            return synchronize(engine,config["workflow"],config["bindings"],config.get("defaults",{}),video,audio,output,stage)
        finally:
            shutil.rmtree(folder)
    return run
