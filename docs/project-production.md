# Local project production

Example configuration (replace all paths with installed local assets):

```json
{
  "voice_model": "/models/voice.onnx",
  "reference": "/assets/character.png",
  "render_engine": "/tools/render-wrapper",
  "lip_engine": "/tools/lip-wrapper",
  "quality_engine": "/tools/quality-wrapper",
  "thresholds": {"identity": 0.8, "lip_sync": 0.8, "voice": 0.8},
  "scenes": [{"prompt": "A character enters a room", "dialogue": "Merhaba"}]
}
```

Thresholds are illustrative only; calibrate with real validation data. The render wrapper accepts --prompt, --reference, --attempt and --output. See lip-sync.md for the lip wrapper. The quality wrapper accepts --video, --reference and --audio and returns JSON numeric identity, lip_sync and voice scores in [0,1]. All wrappers must be trusted and installed separately. Piper, its model configuration, FFmpeg and FFprobe are required. Model weights and wrapper implementations are not bundled. Run python project_pipeline.py project.json workspace. Resume with the same command. Do not edit workspace files while production runs. A changed config or hashed input requires a new workspace. The runner hashes the wrappers but not their transitive model dependencies. Final assembly checks technical quality only.
