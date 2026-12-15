"""Start an existing local ComfyUI installation without exposing it to LAN."""
import argparse
import json
import subprocess
import time
from pathlib import Path
from urllib.request import urlopen

def ready(opener=urlopen):
    try:
        with opener("http://127.0.0.1:8188/system_stats",timeout=2) as response:
            data=json.load(response)
        return (isinstance(data,dict) and isinstance(data.get("system"),dict)
                and isinstance(data.get("devices"),list))
    except (OSError,ValueError):
        return False

def ensure(root,python,timeout=120,probe=ready,spawn=subprocess.Popen):
    if probe():return None
    root=Path(root).resolve()
    python=Path(python).resolve()
    if not (root/"main.py").is_file() or not python.is_file():
        raise FileNotFoundError("ComfyUI main.py or Python executable missing")
    log_path=root/"nova-engine.log"
    with log_path.open("ab") as log:
        process=spawn([str(python),str(root/"main.py"),"--listen","127.0.0.1","--port","8188"],cwd=str(root),stdout=log,stderr=subprocess.STDOUT)
    deadline=time.monotonic()+timeout
    try:
        while time.monotonic()<deadline:
            if process.poll() is not None:raise RuntimeError(f"ComfyUI exited during startup; see {log_path}")
            if probe():return process
            time.sleep(1)
        raise TimeoutError(f"ComfyUI startup timed out; see {log_path}")
    except BaseException:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)
        raise

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    parser.add_argument("python")
    args=parser.parse_args()
    ensure(args.root,args.python)
    print("ComfyUI ready")
