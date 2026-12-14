# Local installation

Run from the repository directory with Python 3.10 or 3.12:
```sh
python setup_local.py speech face voice
```
Optionally include speaker for SpeechBrain and PyTorch. This may download large packages. GPU-specific PyTorch builds may require separate installation. Dependencies are not pinned yet.
Launch with .venv/bin/python server.py on Linux/macOS or .venv\\Scripts\\python.exe server.py on Windows.
Open http://127.0.0.1:8765 and check readiness.
Install FFmpeg, Ollama, ComfyUI, compatible model weights, and trusted lip-sync and quality adapters separately. The installer does not download model weights or configure GPU drivers. Review third-party licenses before commercial use.
