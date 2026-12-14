"""Engine-independent autonomous production controller. Adapters must be supplied."""
import json, os, tempfile
from pathlib import Path

def run(plan, folder, generate, review, assemble, max_attempts=3,repair=None):
    if type(max_attempts) is not int or not 1<=max_attempts<=5:
        raise ValueError("Invalid retry limit")
    scenes=plan["scenes"]
    if not isinstance(scenes,list) or not 1<=len(scenes)<=30:
        raise ValueError("Invalid scene count")
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    state={"status":"running","scenes":[]}
    def save():
        fd,tmp=tempfile.mkstemp(dir=folder)
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as f:json.dump(state,f,ensure_ascii=False,allow_nan=False)
            os.replace(tmp,folder/"progress.json")
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
    if (folder/"progress.json").exists():raise ValueError("Use a new production folder")
    save()
    accepted=[]
    try:
        for i,scene in enumerate(scenes):
            record={"index":i,"attempts":[]};state["scenes"].append(record)
            feedback=""
            verdict=None
            clip=None
            for attempt in range(max_attempts):
                work=folder/f"scene_{i:03d}_attempt_{attempt:02d}"
                work.mkdir()
                previous=accepted[-1] if accepted else None
                repaired=repair(scene,work,clip,verdict) if repair and verdict is not None else None
                clip=Path(repaired if repaired is not None else generate(scene,work,previous,feedback))
                if not clip.is_file() or clip.stat().st_size==0:raise RuntimeError("Missing generated clip")
                verdict=review(scene,clip,accepted[-1] if accepted else None)
                if type(verdict.get("accepted")) is not bool or not isinstance(verdict.get("feedback"),str):
                    raise ValueError("Invalid reviewer response")
                feedback=verdict["feedback"][:4000]
                record["attempts"].append({"clip":str(clip),"accepted":verdict["accepted"],"feedback":feedback,"repair":repaired is not None})
                save()
                if verdict["accepted"]:
                    accepted.append(clip);break
            else:raise RuntimeError(f"Scene {i+1} failed quality review after {max_attempts} attempts")
        film=Path(assemble(accepted,folder/"film.mp4"))
        if not film.is_file() or not film.stat().st_size:raise RuntimeError("Missing final film")
        state.update(status="completed",film=str(film));save()
        return film
    except Exception as exc:
        state.update(status="failed",error=str(exc));save();raise
