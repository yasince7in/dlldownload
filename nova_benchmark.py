"""Opt-in benchmark; successful rendering is not visual acceptance."""
import time
import tempfile
from pathlib import Path
from nova_gpu_manager import candidates

def benchmark(render, devices, workspace, clock=time.monotonic):
    """render(width,height,output_path) must produce a video at output_path."""
    if not devices:
        return {"status":"unavailable","attempts":[]}
    root=Path(workspace)
    root.mkdir(parents=True,exist_ok=True)
    attempts=[]
    for width,height in reversed(candidates(devices)):
        with tempfile.TemporaryDirectory(prefix="benchmark-",dir=root) as folder:
            output=Path(folder)/"sample.mp4"
            started=clock()
            try:
                render(width,height,output)
                if not output.is_file() or output.is_symlink() or not output.stat().st_size:
                    raise RuntimeError("Renderer produced no output")
                outcome="output_created"
                error=None
            except Exception as exc:
                outcome="failed"
                error=type(exc).__name__
            attempts.append({"width":width,"height":height,"seconds":max(0,clock()-started),"outcome":outcome,"error":error,"visual_quality":"unverified"})
            if error:break
    return {"status":"completed","attempts":attempts}
