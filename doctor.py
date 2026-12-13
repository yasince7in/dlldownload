"""Report optional local dependencies without installing anything."""
import json
import shutil
import sys
import urllib.request

def reachable(url):
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(url, timeout=2) as response:
            return 200 <= response.status < 300
    except (OSError, ValueError):
        return False

if __name__ == "__main__":
    print(json.dumps({
        "python": sys.version.split()[0],
        "ffmpeg": shutil.which("ffmpeg"),
        "piper": shutil.which("piper"),
        "ollama_reachable": reachable("http://127.0.0.1:11434/api/tags"),
        "comfyui_reachable": reachable("http://127.0.0.1:8188/system_stats")
    }, indent=2))
