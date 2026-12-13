# Nova Video

Experimental local-first video production toolkit. Nova currently provides a browser scene planner and separate optional adapters for local AI, speech and video assembly. It is not an end-to-end video generator yet.

## Start

Python 3.10+ required. Clone this repository and run `python server.py`, then open http://127.0.0.1:8765. Alternatively open index.html directly for the browser planner.

## Modules

| File | Purpose |
|---|---|
| nova.py | Scene prompt planning |
| local_ai.py | Ollama story planning |
| character_memory.py | Character reference manifests |
| comfy_adapter.py | Local ComfyUI workflow submission |
| job_status.py | ComfyUI history lookup |
| autopilot.py | Batch scene submission and journal |
| voice.py | Local Piper speech synthesis |
| render.py | Silent clip assembly |
| audio_mux.py | Attach narration to video |
| doctor.py | Dependency diagnostics |
| server.py | Local HTTP server |

## Tests

Run `python -m unittest discover -v`. GitHub Actions is configured for Python 3.10 and 3.12. Model integration requires separate manual testing.

## Requirements and limitations

Optional tools and models must be installed separately. No model weights are bundled. Character reference fingerprints do not guarantee visual consistency. The browser UI is not connected to all adapters. Do not expose the development server to the internet.

See [quick start](docs/quickstart.md), [ComfyUI](docs/comfyui.md), [rendering](docs/rendering.md) and [contributing](CONTRIBUTING.md).

## License

Nova Video source code is licensed under the [MIT License](LICENSE). Third-party tools, dependencies and model weights retain their respective licenses.
