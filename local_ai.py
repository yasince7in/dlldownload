"""Optional local story planner using Ollama. No cloud API key required."""
import argparse
import json
import urllib.request
from nova import plan

def generate(story, character, voice, model="qwen2.5:7b"):
    if not all(x.strip() for x in (story, character, voice, model)):
        raise ValueError("All inputs must be nonempty")
    payload = {
        "model": model, "stream": False, "format": "json",
        "messages": [
            {"role": "system", "content": "Create a cinematic scene outline. Return only a JSON object with a scenes array of 1 to 12 nonempty strings. Preserve the supplied character and voice. Include camera, action and dialogue in each scene."},
            {"role": "user", "content": json.dumps({"story": story, "character": character, "voice": voice}, ensure_ascii=False)}
        ]
    }
    request = urllib.request.Request("http://127.0.0.1:11434/api/chat",
        data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request, timeout=180) as response:
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Model response too large")
    result = json.loads(json.loads(raw)["message"]["content"])
    scenes = result.get("scenes") if isinstance(result, dict) else None
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 12 or not all(isinstance(s, str) and s.strip() for s in scenes):
        raise ValueError("Invalid scene outline from model")
    return plan(character, voice, scenes)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--story", required=True)
    p.add_argument("--character", required=True)
    p.add_argument("--voice", required=True)
    p.add_argument("--model", default="qwen2.5:7b")
    a = p.parse_args()
    print(json.dumps(generate(a.story, a.character, a.voice, a.model), ensure_ascii=False, indent=2))
