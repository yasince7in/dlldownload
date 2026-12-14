"""Run only an operator-configured local project; never accept executable paths from HTTP."""
import json
import subprocess
import sys
from pathlib import Path
from threading import Lock

class StudioJobs:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.lock = Lock()
        self.process = None

    def start(self):
        with self.lock:
            if self.process is not None and self.process.poll() is None:
                raise RuntimeError("Production already running")
            config = self.root / "project.local.json"
            if not config.is_file():
                raise ValueError("Configure project.local.json first")
            workspace = self.root / "production.local"
            workspace.mkdir(exist_ok=True)
            with (workspace / "production.log").open("ab") as log:
                self.process = subprocess.Popen([sys.executable,str(self.root/"project_pipeline.py"),str(config),str(workspace)],cwd=self.root,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
            return {"state":"running"}

    def status(self):
        with self.lock:
            code = self.process.poll() if self.process is not None else None
            state = "idle" if self.process is None else "running" if code is None else "completed" if code == 0 else "failed"
            progress = self.root / "production.local" / "progress.json"
            scenes = {}
            if progress.is_file():
                try:
                    scenes = json.loads(progress.read_text(encoding="utf-8")).get("scenes",{})
                except (ValueError,OSError):
                    pass
            return {"state":state,"exit_code":code,"approved":sum(s.get("accepted") is True for s in scenes.values()),"recorded":len(scenes)}
