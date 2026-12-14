#!/usr/bin/env bash
set -euo pipefail
ROOT="${NOVA_HOME:-$HOME/nova-runtime}"
mkdir -p "$ROOT"
command -v nvidia-smi >/dev/null || { echo "NVIDIA driver required"; exit 1; }
nvidia-smi
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null || ! command -v git >/dev/null || ! python3 -m venv --help >/dev/null 2>&1; then
  if [ "$(id -u)" = 0 ]; then SUDO=(); else SUDO=(sudo); fi
  "${SUDO[@]}" apt-get update
  "${SUDO[@]}" apt-get install -y git ffmpeg python3 python3-venv
fi
if [ ! -d "$ROOT/ComfyUI/.git" ]; then
  git clone https://github.com/comfyanonymous/ComfyUI.git "$ROOT/ComfyUI"
fi
cd "$ROOT/ComfyUI"
if [ -n "${COMFY_REV:-}" ]; then git checkout --detach "$COMFY_REV"; fi
python3 -m venv "$ROOT/venv"
PY="$ROOT/venv/bin/python"
"$PY" -m pip install --upgrade pip
"$PY" -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
"$PY" -m pip install -r requirements.txt
"$PY" -c 'import torch; assert torch.cuda.is_available(), "CUDA unavailable"; print(torch.cuda.get_device_name(0)); print(torch.cuda.get_device_properties(0).total_memory)'
git rev-parse HEAD > "$ROOT/comfy-revision.txt"
"$PY" -m pip freeze > "$ROOT/python-lock.txt"
printf 'Start ComfyUI: %q main.py --listen 127.0.0.1 --port 8188\n' "$PY"
echo "Run the start command from $ROOT/ComfyUI. Model weights are not yet installed."
