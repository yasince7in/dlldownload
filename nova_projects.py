import json, uuid, os, tempfile, threading, re
from pathlib import Path

class Projects:
    def __init__(self, root):
        self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True)
        self.lock=threading.RLock()
    def path(self,key):
        if not isinstance(key,str) or not re.fullmatch("[0-9a-f]{32}",key):raise ValueError("Invalid project ID")
        return self.root/(key+".json")
    def save(self,data):
        target=self.path(data["id"])
        fd,tmp=tempfile.mkstemp(dir=self.root)
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as f:json.dump(data,f,ensure_ascii=False)
            os.replace(tmp,target)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
    def create(self,title):
        if not isinstance(title,str) or not title.strip() or len(title)>120:raise ValueError("Invalid title")
        with self.lock:
            data={"id":uuid.uuid4().hex,"title":title.strip(),"scenes":[]}
            self.save(data);return data
    def load(self,key):
        return json.loads(self.path(key).read_text(encoding="utf-8"))
    def list(self):
        with self.lock:return [self.load(p.stem) for p in sorted(self.root.glob("*.json"),key=lambda p:p.stat().st_mtime,reverse=True) if re.fullmatch("[0-9a-f]{32}",p.stem)]
    def add_scene(self,key,prompt,camera="static",reference=None,previous=None,character=None):
        if not isinstance(prompt,str) or not prompt.strip() or len(prompt)>4000:raise ValueError("Invalid prompt")
        from nova_camera import PRESETS
        if camera not in PRESETS:raise ValueError("Invalid camera")
        if reference is not None and (not isinstance(reference,str) or not re.fullmatch("[0-9a-f]{32}",reference)):raise ValueError("Invalid reference")
        with self.lock:
            data=self.load(key)
            if previous is not None and not any(previous in s["clips"] for s in data["scenes"]):raise ValueError("Unknown continuation clip")
            if len(data["scenes"])>=100:raise ValueError("Scene limit")
            scene={"id":uuid.uuid4().hex,"prompt":prompt.strip(),"camera":camera,"reference":reference,"previous":previous,"character":character,"clips":[]}
            data["scenes"].append(scene);self.save(data);return scene
    def attach_clip(self,key,scene_id,clip_id):
        if not isinstance(clip_id,str) or not re.fullmatch("[0-9a-f]{32}",clip_id):raise ValueError("Invalid clip")
        with self.lock:
            data=self.load(key)
            scene=next((s for s in data["scenes"] if s["id"]==scene_id),None)
            if scene is None:raise ValueError("Unknown scene")
            if clip_id not in scene["clips"]:scene["clips"].append(clip_id)
            self.save(data);return scene
