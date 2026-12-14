"""Use only with dedicated local model servers, not shared workloads."""
import json
from urllib.request import Request,urlopen

class Resources:
    def __init__(self,engine,opener=urlopen):
        if engine.base not in ("http://127.0.0.1:8188","http://localhost:8188"):
            raise ValueError("Dedicated local ComfyUI required")
        self.engine=engine
        self.opener=opener
    def release_video(self):
        queue=self.engine.request("/queue")
        if queue.get("queue_running") or queue.get("queue_pending"):
            raise RuntimeError("Cannot release models while ComfyUI has active jobs")
        req=Request(self.engine.base+"/free",data=json.dumps({"unload_models":True,"free_memory":True}).encode(),headers={"Content-Type":"application/json"})
        with self.opener(req,timeout=30) as response:
            response.read()
    def release_language(self,model):
        req=Request("http://127.0.0.1:11434/api/generate",data=json.dumps({"model":model,"keep_alive":0,"stream":False}).encode(),headers={"Content-Type":"application/json"})
        with self.opener(req,timeout=60) as response:
            result=json.load(response)
        if result.get("error"):raise RuntimeError(result["error"])
