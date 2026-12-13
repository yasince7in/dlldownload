"""Check local runtime readiness without cloud requests or API keys."""
import json
import shutil
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def readiness():
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    result = {"executables": {name: bool(shutil.which(name)) for name in ("ffmpeg", "piper", "ollama")}, "services": {}, "workflow": (ROOT / "workflow.local.json").is_file()}
    for name, url in (("ollama", "http://127.0.0.1:11434/api/tags"), ("comfyui", "http://127.0.0.1:8188/system_stats")):
        try:
            with opener.open(url, timeout=2) as response:
                raw = response.read(1000001)
                if len(raw) > 1000000:
                    raise ValueError("Response too large")
                data = json.loads(raw)
                result["services"][name] = {"reachable": True}
                if name == "ollama":
                    result["services"][name]["models"] = [m["name"] for m in data.get("models", []) if isinstance(m, dict) and isinstance(m.get("name"), str)]
        except (OSError, ValueError, TypeError, AttributeError):
            result["services"][name] = {"reachable": False}
    return result

if __name__ == "__main__":
    print(json.dumps(readiness(), indent=2))
