# Quick start

Clone the repository and use Python 3.10 or newer. Run `python server.py` and open http://127.0.0.1:8765 in your browser. The studio currently creates plans in the browser. The server also exposes POST /api/plan with JSON fields character, voice, scenes (an array of strings). Run `python -m unittest discover -v` for the planner tests.

Optional dependencies: run `python doctor.py` to check local services. Ollama, ComfyUI, Piper and FFmpeg are separate installations. See rendering.md and comfyui.md. The server is a loopback-only development server, not a public hosting service. No automatic end-to-end rendering is implemented yet.
