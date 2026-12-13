"""Create approximate scene-level subtitles without external services."""
import argparse
import json
from pathlib import Path
import math

def timestamp(ms):
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def subtitles(scenes):
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 100:
        raise ValueError("Expected 1 to 100 scenes")
    start = 0
    blocks = []
    for i, scene in enumerate(scenes, 1):
        duration = scene.get("duration")
        dialogue = scene.get("dialogue")
        if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration) or not 0.001 <= duration <= 3600:
            raise ValueError("Invalid scene duration")
        if not isinstance(dialogue, str) or not dialogue.strip():
            raise ValueError("Missing dialogue")
        end = start + round(duration * 1000)
        clean = " ".join(dialogue.split())
        blocks.append(f"{i}\n{timestamp(start)} --> {timestamp(end)}\n{clean}\n")
        start = end
    return "\n".join(blocks)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    content = subtitles(json.loads(a.manifest.read_text(encoding="utf-8")))
    with a.output.open("x", encoding="utf-8") as f:
        f.write(content)
