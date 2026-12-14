# Studio finishing

In the trusted local project.local.json configuration, optionally add:
```json
{"soundtrack":"/absolute/path/music.wav","cinema":{"preset":"warm","height":1080}}
```
Merge these keys into the existing project, not a replacement configuration.
Supported presets: natural, warm, cool. Heights: 720, 1080, 2160.
2160 is conventional Lanczos scaling, not AI detail restoration.
The original movie is retained. Long productions apply finishing once after concatenation.
Run python server.py and open http://127.0.0.1:8765.
Long story mode separates chapters using blank lines.
Install trusted local model engines and configure their paths before production.
No paid API is required by this repository. Model licenses, hardware, electricity and disk capacity still apply.
Not yet implemented: multi-speaker shots, automatic Foley generation, emotional voice synthesis, full timeline editor, automatic model installation, neural super-resolution, independent calibrated lip-sync model.
