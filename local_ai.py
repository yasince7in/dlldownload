"""Optional local story planner using Ollama. No cloud API key required."""
import argparse
import json
import urllib.request
def parse_outline(result, character, voice):
    scenes = result.get("scenes") if isinstance(result,dict) else None
    if not isinstance(scenes,list) or not 1 <= len(scenes) <= 12:
        raise ValueError("Invalid scene count")
    output = []
    for i, scene in enumerate(scenes,1):
        if not isinstance(scene,dict):
            raise ValueError("Expected structured scene")
        fields = {k:scene.get(k) for k in ("visual","dialogue","camera")}
        if not all(isinstance(v,str) and 0 < len(v.strip()) <= 4000 for v in fields.values()):
            raise ValueError("Invalid scene fields")
        output.append({"id":i,"character":"default","prompt":f"Keep character consistent: {character}. Camera: {fields['camera']}. Scene: {fields['visual']}","dialogue":fields["dialogue"],"camera":fields["camera"]})
    return {"version":2,"character":character,"voice":voice,"scenes":output}


def generate(story, character, voice, model="qwen2.5:7b"):
    if not all(x.strip() for x in (story, character, voice, model)):
        raise ValueError("All inputs must be nonempty")
    payload = {
        "model": model, "stream": False, "format": "json",
        "messages": [
            {"role": "system", "content": "Create a cinematic single-character story. Return only a JSON object with a scenes array of 1 to 12 objects, each with nonempty string fields visual, camera, dialogue. Visual describes action, setting and lighting without spoken words. Camera describes shot and movement. Dialogue contains only natural spoken Turkish, matching the supplied voice and dialect, no speaker labels or stage directions. Preserve character appearance and wardrobe across scenes."},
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
    return parse_outline(result, character, voice)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--story", required=True)
    p.add_argument("--character", required=True)
    p.add_argument("--voice", required=True)
    p.add_argument("--model", default="qwen2.5:7b")
    a = p.parse_args()
    print(json.dumps(generate(a.story, a.character, a.voice, a.model), ensure_ascii=False, indent=2))
