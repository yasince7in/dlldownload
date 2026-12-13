# Integrated quality gates

Optional project JSON fields: speech_model (local faster-whisper model directory), speech_device (cpu or cuda), max_wer; face_detector and face_recognizer (local YuNet and SFace ONNX files), face_threshold; speaker_model (local SpeechBrain model directory), speaker_threshold.

Install compatible OpenCV, faster-whisper, SpeechBrain and PyTorch in the local environment as needed. Use only trusted model assets and configuration files; SpeechBrain configurations may execute code. Calibrate thresholds with representative videos. Face analysis supports single visible characters. Speaker comparison measures similarity to the synthesized reference, not emotional naturalness. These optional gates supplement, not replace, the required external semantic evaluator including lip-sync scoring. Hardware diagnostics do not automatically tune models. No model weights are bundled.

The browser hardware panel is available through python server.py. Drafts are stored locally in the browser and are not full production workspaces.
