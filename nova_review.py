import base64,json,subprocess,tempfile
from pathlib import Path
from urllib.request import Request,urlopen
from nova_spoken_film import duration

def review(scene,clip,previous=None,*,model,ffmpeg="ffmpeg",ffprobe="ffprobe",opener=urlopen,speech_reviewer=None,reference=None):
    seconds=duration(clip,ffprobe)
    if seconds<=0: return {"accepted":False,"feedback":"Empty video"}
    if "seconds" in scene and abs(seconds-scene["seconds"])>0.5:
        return {"accepted":False,"feedback":f"Duration {seconds:.2f}s differs from target {scene['seconds']}s"}
    from nova_audio_review import inspect as audio_inspect,warnings as audio_warnings
    audio=audio_inspect(clip,ffmpeg,ffprobe)
    audio_issues=audio_warnings(audio,scene)
    if audio_issues:return {"accepted":False,"feedback":"; ".join(audio_issues),"audio":audio,"failure_kind":"audio"}
    speech=None
    if scene.get("dialogue") and speech_reviewer is not None:
        speech=speech_reviewer.review(clip,scene["dialogue"])
        if not speech["accepted"]:return {"accepted":False,"feedback":speech["feedback"],"speech":speech,"failure_kind":"speech"}
    from nova_motion_review import inspect,warnings
    metrics=inspect(clip,ffmpeg,ffprobe)
    issues=warnings(metrics,scene)
    if issues: return {"accepted":False,"feedback":"; ".join(issues),"motion":metrics,"failure_kind":"motion"}
    with tempfile.TemporaryDirectory() as tmp:
        images=[]
        for source,times in [(clip,[seconds*.1,seconds*.5,seconds*.9])]+([(previous,[duration(previous,ffprobe)*.9])] if previous else []):
            for t in times:
                target=Path(tmp)/f"{len(images)}.jpg"
                subprocess.run([ffmpeg,"-nostdin","-v","error","-ss",str(t),"-i",str(source),"-frames:v","1","-vf","scale=640:-2",str(target)],check=True,timeout=60)
                images.append(base64.b64encode(target.read_bytes()).decode())
        roles=["candidate start","candidate middle","candidate end"]
        if previous:roles.append("preceding shot")
        if reference:
            target=Path(tmp)/"reference.jpg"
            subprocess.run([ffmpeg,"-nostdin","-v","error","-i",str(reference),"-frames:v","1","-vf","scale=640:-2",str(target)],check=True,timeout=60)
            images.append(base64.b64encode(target.read_bytes()).decode())
            roles.append("same-speaker reference")
        from nova_visual_inspector import instruction,validate
        guidance=instruction(roles)
        payload={"model":model,"stream":False,"format":"json","messages":[{"role":"system","content":guidance},{"role":"user","content":json.dumps(scene,ensure_ascii=False),"images":images}]}
        req=Request("http://127.0.0.1:11434/api/chat",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        with opener(req,timeout=300) as response: result=json.load(response)
        verdict=json.loads(result["message"]["content"])
        verdict=validate(verdict)
        verdict["speech"]=speech
        verdict["audio"]=audio
        verdict["motion"]=metrics
        return verdict
