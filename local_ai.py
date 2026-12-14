"""Optional local story planner using Ollama. No cloud API key required."""
import argparse
import json
import urllib.request
EMOTION_PACE={"neutral":1.0,"sad":0.8,"calm":0.9,"excited":1.15,"angry":1.2,"comic":1.1}
def parse_outline(result, character, voice, cast=None):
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
        speaker = scene.get("character","default") if cast is None else scene.get("character")
        if not isinstance(speaker,str) or (speaker not in cast if cast is not None else speaker != "default"):
            raise ValueError("Unknown speaker")
        appearance = cast[speaker]["appearance"] if cast is not None else character
        emotion=scene.get("emotion","neutral")
        if not isinstance(emotion,str) or emotion not in EMOTION_PACE: emotion="neutral"
        output.append({"emotion":emotion,"pace":EMOTION_PACE[emotion],"visual":fields["visual"],"id":i,"character":speaker,"prompt":f"Keep character consistent: {appearance}. Camera: {fields['camera']}. Scene: {fields['visual']}","dialogue":fields["dialogue"],"camera":fields["camera"]})
    return {"version":2,"character":character,"voice":voice,"scenes":output}


def generate(story, character, voice, model="qwen2.5:7b", cast=None):
    if not all(x.strip() for x in (story, character, voice, model)):
        raise ValueError("All inputs must be nonempty")
    payload = {
        "model": model, "stream": False, "format": "json",
        "messages": [
            {"role": "system", "content": "Create a cinematic single-character story. Return only a JSON object with a scenes array of 1 to 12 objects, each with nonempty string fields visual, camera, dialogue. Visual describes action, setting and lighting without spoken words. Camera describes shot and movement. Dialogue contains only natural spoken Turkish, matching the supplied voice and dialect, no speaker labels or stage directions. Preserve character appearance and wardrobe across scenes."},
            {"role": "user", "content": json.dumps({"story": story, "character": character, "voice": voice}, ensure_ascii=False)}
        ]
    }
    if cast is not None:
        if not isinstance(cast,dict) or not 1 <= len(cast) <= 32 or not all(isinstance(k,str) and k.strip() and isinstance(v,dict) and all(isinstance(v.get(field),str) and v[field].strip() for field in ("appearance","voice")) for k,v in cast.items()):
            raise ValueError("Invalid cast")
        payload["messages"][0]["content"] = "Create a cinematic Turkish story using only the supplied cast. Return JSON scenes (1 to 12), each with character (exact cast key), visual, camera, dialogue. Each shot has only one visible speaking character. Use alternating reaction shots for conversations. Preserve wardrobe, setting, voice and dialect. Dialogue is spoken Turkish only."
        payload["messages"][1]["content"] = json.dumps({"story":story,"cast":cast},ensure_ascii=False)
    payload["messages"][0]["content"] += " Include emotion for each scene, one of neutral, sad, calm, excited, angry, comic. Do not put emotion labels in spoken dialogue."
    request = urllib.request.Request("http://127.0.0.1:11434/api/chat",
        data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request, timeout=180) as response:
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Model response too large")
    result = json.loads(json.loads(raw)["message"]["content"])
    return parse_outline(result, character, voice, cast)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--story", required=True)
    p.add_argument("--character", required=True)
    p.add_argument("--voice", required=True)
    p.add_argument("--model", default="qwen2.5:7b")
    a = p.parse_args()
    print(json.dumps(generate(a.story, a.character, a.voice, a.model), ensure_ascii=False, indent=2))
