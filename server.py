"""Local-only Nova Studio server; no external dependencies."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
from nova import plan
from local_ai import generate
from urllib.error import URLError
from threading import BoundedSemaphore
AI_SLOT = BoundedSemaphore(1)

ROOT = Path(__file__).resolve().parent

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

    def do_GET(self):
        if self.path == "/":
            self.reply(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/health":
            self.json_reply(200, {"status": "ok", "service": "nova"})
        else:
            self.json_reply(404, {"error": "Not found"})

    def do_POST(self):
        if self.path not in ("/api/plan", "/api/story"):
            self.json_reply(404, {"error": "Not found"})
            return
        if self.headers.get("Origin") not in (None, "http://127.0.0.1:8765"):
            self.json_reply(403, {"error": "Origin not allowed"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 65536:
                raise ValueError("Invalid request size")
            data = json.loads(self.rfile.read(size))
            if self.path == "/api/story":
                fields = [data[k] for k in ("story", "character", "voice")]
                if not all(isinstance(x, str) and x.strip() and len(x) <= 12000 for x in fields):
                    raise ValueError("Invalid story fields")
                if not AI_SLOT.acquire(blocking=False):
                    self.json_reply(429, {"error": "Story planner busy"})
                    return
                try:
                    result = generate(*fields)
                    self.json_reply(200, result)
                except (URLError, TimeoutError, ValueError, KeyError, TypeError):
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
