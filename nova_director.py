"""Local director using Ollama; generated plans are validated before production."""
import json
from urllib.request import Request,urlopen
from nova_video_workflow import bind_workflow

def validate(plan,cast):
    scenes=plan["scenes"]
    if not isinstance(scenes,list) or not 1<=len(scenes)<=30: raise ValueError("Invalid scene count")
    for scene in scenes:
        for key in ("visual","camera","lighting"):
            if not isinstance(scene[key],str) or not scene[key].strip() or len(scene[key])>4000: raise ValueError("Invalid "+key)
        if type(scene["seconds"]) not in (int,float) or not 1<=scene["seconds"]<=15: raise ValueError("Invalid scene duration")
        for line in scene.get("dialogue",[]):
            if line["character"] not in cast or not isinstance(line["text"],str) or not line["text"].strip(): raise ValueError("Invalid dialogue")
    return plan

def direct(story,cast,model,endpoint="http://127.0.0.1:11434",opener=urlopen):
    if not story.strip() or len(story)>20000 or not cast: raise ValueError("Story and cast required")
    instruction="Plan cinematic scenes. Return JSON object with scenes array. Each scene has visual, camera, lighting (English strings), seconds (1-15), dialogue (array of character and text; natural Turkish speech). Preserve cast identity and wardrobe. Use only supplied character names."
    payload={"model":model,"stream":False,"format":"json","messages":[{"role":"system","content":instruction},{"role":"user","content":json.dumps({"story":story,"cast":cast},ensure_ascii=False)}]}
    req=Request(endpoint.rstrip("/")+"/api/chat",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    with opener(req,timeout=300) as response: result=json.load(response)
    return validate(json.loads(result["message"]["content"]),cast)

def compile_production(plan,cast,template,bindings,defaults,reference):
    validate(plan,cast)
    scenes=[]
    for scene in plan["scenes"]:
        values=dict(defaults)
        values["prompt"]=f'{scene["visual"]}. Camera: {scene["camera"]}. Lighting: {scene["lighting"]}. Character identities: {json.dumps(cast,ensure_ascii=False)}'
        if "seconds" in bindings: values["seconds"]=scene["seconds"]
        bind_workflow(template,bindings,values)
        scenes.append({"workflow":template,"bindings":bindings,"values":values,"dialogue":scene.get("dialogue",[]),"planned_seconds":scene["seconds"]})
    return {"initial_reference":str(reference),"scenes":scenes}
