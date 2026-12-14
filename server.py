"""Local-only Nova Studio server; no external dependencies."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import re
from urllib.parse import urlsplit, parse_qs
from project_archive import archive, resolve_movie
from nova import plan
from studio_jobs import StudioJobs
from hardware import inspect_hardware
from preflight import check as preflight
from model_profile import local_profile
from local_setup import readiness
from comfy_adapter import submit
from job_status import status
from local_ai import generate
from series_director import plan_series
from urllib.error import URLError
from threading import BoundedSemaphore
AI_SLOT = BoundedSemaphore(1)

ROOT = Path(__file__).resolve().parent
JOBS = StudioJobs(ROOT)

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data, content_type="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def json_reply(self, status, obj):
        self.reply(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def valid_host(self):
        return self.headers.get("Host") == "127.0.0.1:" + str(self.server.server_port)

    def do_GET(self):
        if not self.valid_host():
            self.json_reply(403, {"error": "Host not allowed"})
            return
        if self.path == "/":
            self.reply(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/archive":
            self.json_reply(200, archive(ROOT / "production.local"))
        elif urlsplit(self.path).path == "/api/movie":
            key = parse_qs(urlsplit(self.path).query).get("id",[None])[0]
            self.movie_reply(key)
        elif self.path == "/api/production":
            self.json_reply(200, JOBS.status())
        elif self.path == "/api/preflight":
            self.json_reply(200, preflight(ROOT))
        elif self.path == "/api/profile":
            self.json_reply(200, local_profile(ROOT))
        elif self.path == "/api/hardware":
            self.json_reply(200, inspect_hardware())
        elif self.path == "/api/readiness":
            self.json_reply(200, readiness())
        elif self.path == "/api/health":
            self.json_reply(200, {"status": "ok", "service": "nova"})
        else:
            self.json_reply(404, {"error": "Not found"})

    def movie_reply(self, key=None):
        path = JOBS.movie() if key is None else resolve_movie(ROOT / 'production.local',key)
        if path is None:
            self.json_reply(404, {"error":"No completed movie"})
            return
        with path.open("rb") as f:
            size = path.stat().st_size
            start, end = 0, size-1
            value = self.headers.get("Range")
            if value:
                match = re.fullmatch(r"bytes=(\d+)-(\d*)",value)
                if match:
                    start = int(match[1])
                    end = min(int(match[2]),size-1) if match[2] else size-1
                if not match or start > end or start >= size:
                    self.send_response(416)
                    self.send_header("Content-Range",f"bytes */{size}")
                    self.end_headers()
                    return
            self.send_response(206 if value else 200)
            self.send_header("Content-Type","video/mp4")
            self.send_header("Accept-Ranges","bytes")
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Length",str(end-start+1))
            if value:
                self.send_header("Content-Range",f"bytes {start}-{end}/{size}")
            self.end_headers()
            f.seek(start)
            remaining=end-start+1
            try:
                while remaining:
                    chunk=f.read(min(remaining,65536))
                    if not chunk: break
                    self.wfile.write(chunk)
                    remaining-=len(chunk)
            except (BrokenPipeError,ConnectionResetError):
                pass

    def do_POST(self):
        if not self.valid_host():
            self.json_reply(403, {"error": "Host not allowed"})
            return
        if self.path not in ("/api/plan", "/api/story", "/api/render", "/api/job", "/api/production/start"):
            self.json_reply(404, {"error": "Not found"})
            return
        if self.headers.get("Origin") not in (None, "http://127.0.0.1:8765"):
            self.json_reply(403, {"error": "Origin not allowed"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            limit = 8 * 1024 * 1024 if self.path == '/api/production/start' else 65536
            if not 0 < size <= limit:
                raise ValueError("Invalid request size")
            data = json.loads(self.rfile.read(size))
            if self.path == "/api/production/start":
                try:
                    if not isinstance(data, dict):
                        raise ValueError("Expected JSON object")
                    self.json_reply(202, JOBS.start(data.get("scenes")))
                except (ValueError, RuntimeError, OSError) as exc:
                    self.json_reply(409, {"error": str(exc)})
                return
            if self.path in ("/api/render", "/api/job"):
                try:
                    if self.path == "/api/job":
                        result = status(data["job_id"])
                    else:
                        # Only a locally installed, trusted workflow may be used.
                        workflow_file = ROOT / "workflow.local.json"
                        if not workflow_file.is_file():
                            self.json_reply(503, {"error": "Install a trusted workflow.local.json first"})
                            return
                        workflow = json.loads(workflow_file.read_text(encoding="utf-8"))
                        node, prompt = data["node"], data["prompt"]
                        if not isinstance(node, str) or not isinstance(prompt, str) or not 0 < len(prompt.strip()) <= 16000:
                            raise ValueError("Invalid render fields")
                        result = submit(workflow, node, prompt)
                    self.json_reply(200, result)
                except (URLError, TimeoutError, RuntimeError, OSError):
                    self.json_reply(503, {"error": "Local ComfyUI unavailable"})
                except (ValueError, TypeError, KeyError, AttributeError):
                    self.json_reply(400, {"error": "Invalid workflow or job request"})
                return
            if self.path == "/api/story":
                fields = [data[k] for k in ("story", "character", "voice")]
                if not all(isinstance(x, str) and x.strip() and len(x) <= 12000 for x in fields):
                    raise ValueError("Invalid story fields")
                if not AI_SLOT.acquire(blocking=False):
                    self.json_reply(429, {"error": "Story planner busy"})
                    return
                try:
                    cast = None
                    if data.get("use_cast") is True:
                        config = json.loads((ROOT / "project.local.json").read_text(encoding="utf-8"))
                        cast = {name:{"appearance":entry["appearance"],"voice":entry["voice_description"]} for name,entry in config["characters"].items()}
                    if data.get("series") is True:
                        chapters = [c.strip() for c in fields[0].split("\n\n") if c.strip()]
                        result = plan_series(chapters, fields[1], fields[2], cast=cast)
                    else:
                        result = generate(*fields, cast=cast)
                    self.json_reply(200, result)
                except (URLError, TimeoutError, ValueError, KeyError, TypeError, OSError, AttributeError):
                    self.json_reply(503, {"error": "Local Ollama unavailable or invalid model response"})
                finally:
                    AI_SLOT.release()
                return
            character, voice, scenes = data["character"], data["voice"], data["scenes"]
            if not isinstance(character, str) or not isinstance(voice, str) or not isinstance(scenes, list) or not 1 <= len(scenes) <= 100 or not all(isinstance(s, str) for s in scenes):
                raise ValueError("Invalid plan fields")
            self.json_reply(200, plan(character, voice, scenes))
        except (ValueError, TypeError, KeyError):
            self.json_reply(400, {"error": "Invalid plan request"})

if __name__ == "__main__":
    print("Nova Studio: http://127.0.0.1:8765")
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
