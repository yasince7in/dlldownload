"""Local ComfyUI execution backend. Model workflows are supplied explicitly."""
import json
import time
import uuid
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode,urlsplit

class VideoEngine:
    def __init__(self,base="http://127.0.0.1:8188"):
        u=urlsplit(base)
        if u.scheme not in ("http","https") or not u.hostname or u.username or u.password or u.query or u.fragment:
            raise ValueError("Invalid ComfyUI endpoint")
        self.base=base.rstrip("/")
    def request(self,path,payload=None,raw=False):
        data=None if payload is None else json.dumps(payload).encode()
        req=Request(self.base+path,data=data,headers={"Content-Type":"application/json"})
        with urlopen(req,timeout=60) as response:
            return response.read() if raw else json.load(response)
    def capabilities(self):
        return self.request("/object_info")
    def submit(self,workflow):
        if not isinstance(workflow,dict) or not workflow:
            raise ValueError("Expected ComfyUI API workflow")
        available=self.capabilities()
        missing=sorted({node["class_type"] for node in workflow.values()}-set(available))
        if missing: raise ValueError("Missing nodes: "+", ".join(missing))
        result=self.request("/prompt",{"prompt":workflow,"client_id":str(uuid.uuid4())})
        if result.get("node_errors"): raise RuntimeError(str(result["node_errors"]))
        return result["prompt_id"]
    def wait(self,prompt_id,timeout=1800):
        if not 0<timeout<=86400: raise ValueError("Invalid timeout")
        deadline=time.monotonic()+timeout
        while time.monotonic()<deadline:
            item=self.request("/history/"+str(uuid.UUID(prompt_id))).get(prompt_id)
            if item:
                status=item.get("status",{})
                if status.get("status_str")=="error": raise RuntimeError(str(status))
                if status.get("completed"): return item["outputs"]
            time.sleep(2)
        raise TimeoutError("Video generation still pending or running")
    def download_video(self,outputs,destination):
        for node in outputs.values():
            for kind in ("videos","gifs","images"):
                for entry in node.get(kind,[]):
                    if Path(entry["filename"]).suffix.lower()!=".mp4": continue
                    data=self.request("/view?"+urlencode({k:entry[k] for k in ("filename","subfolder","type") if k in entry}),raw=True)
                    if len(data)<12 or data[4:8]!=b"ftyp": raise ValueError("Invalid MP4 response")
                    dest=Path(destination)
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    temp=dest.with_suffix(dest.suffix+".part")
                    temp.write_bytes(data)
                    temp.replace(dest)
                    return dest
        raise RuntimeError("Workflow returned no MP4 output")
    def generate(self,workflow,destination,timeout=1800):
        return self.download_video(self.wait(self.submit(workflow),timeout),destination)
