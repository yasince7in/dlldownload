# Optional XTTS v2 setup

Use Python 3.10 or 3.12 and a separate environment to avoid conflicts with Piper.
From the repository directory on Linux:

```sh
python setup_local.py xtts --env .venv-xtts
```

Install compatible PyTorch builds for your hardware if needed. Dependencies are not pinned or verified on GPU.
Obtain trusted XTTS v2 weights under their applicable license; the model is not MIT licensed merely because Nova is.
Place config.json, model.pth, vocab.json and any additional checkpoint assets in a local model directory.
Create a trusted executable wrapper (replace absolute paths):

```sh
#!/bin/sh
export NOVA_XTTS_MODEL=/absolute/path/to/models.local/xtts
export NOVA_XTTS_DEVICE=cpu
exec /absolute/path/to/.venv-xtts/bin/python /absolute/path/to/xtts_runner.py "$@"
```

Make the wrapper executable with chmod +x. Set expressive_engine to its absolute path and voice_reference to an authorized reference WAV in project.local.json.
For CUDA, install a compatible PyTorch build and set NOVA_XTTS_DEVICE=cuda.
Model weights are not downloaded automatically. Emotion labels are not guaranteed by XTTS.
Actual inference and performance require local testing.
