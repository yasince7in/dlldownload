from pathlib import Path
from nova_scene_continuity import final_frame

class EnvironmentMemory:
    def __init__(self,root,extract=final_frame):
        self.root=Path(root)
        self.extract=extract
        self.frames={}
    def remember(self,scene,clip):
        group=scene.get("scene_group")
        if group is None:return
        key=(group,scene.get("speaker"))
        self.root.mkdir(parents=True,exist_ok=True)
        path=self.root/f"reference_{len(self.frames)}.png"
        if key in self.frames:path=self.frames[key]
        self.extract(clip,path)
        self.frames[key]=path
    def reference(self,scene):
        return self.frames.get((scene.get("scene_group"),scene.get("speaker")))
