"""Run only an operator-configured local project; never accept executable paths from HTTP."""
import json
import math
import hashlib
import subprocess
import sys
from pathlib import Path
from threading import Lock

class StudioJobs:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.lock = Lock()
        self.process = None
        self.series = False
        self.workspace = self.root / 'production.local'

    def start(self, scenes=None):
        with self.lock:
            if self.process is not None and self.process.poll() is None:
                raise RuntimeError("Production already running")
            config = self.root / "project.local.json"
            if not config.is_file():
                raise ValueError("Configure project.local.json first")
            workspace = self.root / "production.local"
            workspace.mkdir(exist_ok=True)
            if scenes is not None:
                if not isinstance(scenes,list) or not scenes:
                    raise ValueError("Expected nonempty scenes")
                clean = []
                template = json.loads(config.read_text(encoding="utf-8"))
                cast = template.get("characters", {"default": {}})
                for scene in scenes:
                    if not isinstance(scene,dict):
                        raise ValueError("Invalid scene")
                    item = {k:scene.get(k) for k in ("prompt","dialogue")}
                    if not all(isinstance(v,str) and 0 < len(v.strip()) <= 16000 for v in item.values()):
                        raise ValueError("Every scene needs prompt and dialogue")
                    name = scene.get("character","default")
                    if not isinstance(name,str) or name not in cast:
                        raise ValueError("Unknown character")
                    item["character"] = name
                    if "pace" in scene:
                        pace=scene["pace"]
                        if type(pace) not in (int,float) or not math.isfinite(pace) or not 0.7<=pace<=1.4:
                            raise ValueError("Invalid speech pace")
                        item["pace"]=pace
                    if "emotion" in scene:
                        emotion=scene["emotion"]
                        if emotion not in ("neutral","sad","calm","comic","excited","angry"):
                            raise ValueError("Invalid scene emotion")
                        item["emotion"]=emotion
                    clean.append(item)
                template["scenes"] = clean
                payload = json.dumps(template,sort_keys=True,ensure_ascii=False)
                key = hashlib.sha256(payload.encode()).hexdigest()
                workspace = workspace / key
                workspace.mkdir(exist_ok=True)
                config = workspace / "project.json"
                if not config.exists():
                    config.write_text(payload,encoding="utf-8")
                elif config.read_text(encoding="utf-8") != payload:
                    raise ValueError("Stored project differs")
            settings = json.loads(config.read_text(encoding="utf-8"))
            self.series = len(settings.get("scenes",[])) > 100
            self.workspace = workspace
            engine = "series_production.py" if self.series else "project_pipeline.py"
            with (workspace / "production.log").open("ab") as log:
                self.process = subprocess.Popen([sys.executable,str(self.root/engine),str(config),str(workspace)],cwd=self.root,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
            return {"state":"running"}

    def status(self):
        with self.lock:
            code = self.process.poll() if self.process is not None else None
            state = "idle" if self.process is None else "running" if code is None else "completed" if code == 0 else "failed"
            paths = list(self.workspace.glob("*/batch-*/progress.json")) if self.series else [self.workspace/"progress.json"]
            approved = recorded = 0
            for progress in paths:
                try:
                    scenes = json.loads(progress.read_text(encoding="utf-8")).get("scenes",{})
                    approved += sum(s.get("accepted") is True for s in scenes.values())
                    recorded += len(scenes)
                except (ValueError,OSError,AttributeError):
                    continue
            return {"state":state,"exit_code":code,"approved":approved,"recorded":recorded,"series":self.series}

    def movie(self):
        with self.lock:
            if self.process is None or self.process.poll() != 0:
                return None
            roots = list(self.workspace.glob("*/series.json")) if self.series else [self.workspace/"progress.json"]
            if len(roots) != 1:
                return None
            base = roots[0].parent
            stem = "series" if self.series else "movie"
            for suffix in ("-effects-mixed-cinema","-effects-cinema","-effects-mixed","-effects","-mixed-cinema","-cinema","-mixed",""):
                path = base/(stem+suffix+".mp4")
                if path.is_file() and path.resolve().is_relative_to(self.workspace.resolve()):
                    return path.resolve()
            return None
