"""Read-only runtime diagnostics for Nova's Colab worker."""
import json
import shutil
import sys
from pathlib import Path
import urllib.request

def probe(root="/content", engine="http://127.0.0.1:8188"):
    result = {"python": sys.version.split()[0],
              "disk_free_gib": round(shutil.disk_usage(root).free / 2**30, 2),
              "ffmpeg": bool(shutil.which("ffmpeg")),
              "ffprobe": bool(shutil.which("ffprobe")),
              "cuda_compute": False, "comfy_ready": False}
    try:
        import torch
        result["torch"] = torch.__version__
        if torch.cuda.is_available():
            result["gpu"] = torch.cuda.get_device_name(0)
            result["vram_gib"] = round(torch.cuda.get_device_properties(0).total_memory / 2**30, 2)
            x = torch.ones((32,32), device="cuda", dtype=torch.float16)
            result["cuda_compute"] = (x @ x)[0,0].item() == 32
            del x
            torch.cuda.empty_cache()
    except Exception as exc:
        result["cuda_error"] = str(exc)
    try:
        with urllib.request.urlopen(engine + "/system_stats", timeout=5) as response:
            data = json.load(response)
        result["comfy_ready"] = "system" in data and bool(data.get("devices"))
    except Exception as exc:
        result["comfy_error"] = str(exc)
    models = Path(root) / "ComfyUI" / "models"
    result["model_files"] = sorted(str(p.relative_to(models)) for p in models.rglob("*.safetensors") if p.is_file())
    return result

if __name__ == "__main__":
    print(json.dumps(probe(), indent=2))
