# Expressive voice configuration

In the trusted local project configuration, each character may specify
`expressive_engine` (an installed executable) and `voice_reference` (an authorized reference WAV), alongside the existing visual `reference`.
Piper characters continue to use `voice_model`. The adapter reads UTF-8 dialogue on stdin and accepts --reference, --emotion, --pace and --output.
It must produce PCM WAV. No expressive model or executable is bundled.
The studio sends only scene emotion and pace, never executable paths.
Preflight may still require Piper assets; configure and test the external engine before production.
