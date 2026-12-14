import json
import os
import re
import hashlib
import tempfile
from pathlib import Path

class CastStore:
    def __init__(self,root):
        self.root=Path(root)
        self.root.mkdir(parents=True,exist_ok=True)
    def path(self,key):
        if not isinstance(key,str) or not re.fullmatch(r"[a-z0-9_-]{1,64}",key):
            raise ValueError("Invalid character ID")
        return self.root/(key+".json")
    def save(self,key,profile,reference):
        path=self.path(key)
        if not isinstance(reference,bytes) or not reference.startswith(b"\x89PNG\r\n\x1a\n") or len(reference)>8*1024*1024:
            raise ValueError("Invalid PNG reference")
        fields=("name","appearance","wardrobe","personality","dialect","voice_id")
        data={}
        for field in fields:
            value=profile.get(field,"")
            if not isinstance(value,str) or len(value)>2000: raise ValueError("Invalid "+field)
            data[field]=value.strip()
        if not data["name"] or not data["appearance"]: raise ValueError("Name and appearance required")
        digest=hashlib.sha256(reference).hexdigest()
        self.atomic(self.root/(digest+".png"),reference)
        data.update(id=key,reference_sha256=digest)
        self.atomic(path,json.dumps(data,ensure_ascii=False).encode())
        return data
    def atomic(self,path,data):
        fd,tmp=tempfile.mkstemp(dir=self.root)
        try:
            with os.fdopen(fd,"wb") as f: f.write(data)
            os.replace(tmp,path)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
    def load(self,key):
        data=json.loads(self.path(key).read_text(encoding="utf-8"))
        digest=data["reference_sha256"]
        if not re.fullmatch(r"[a-f0-9]{64}",digest): raise ValueError("Invalid reference hash")
        reference=(self.root/(digest+".png")).read_bytes()
        if hashlib.sha256(reference).hexdigest()!=digest: raise ValueError("Reference corrupted")
        return data,reference
    def list(self):
        return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(self.root.glob("*.json"))]
    def scene(self,key,prompt):
        data,reference=self.load(key)
        return "\n".join([data["appearance"],data["wardrobe"],data["personality"],prompt]),reference
