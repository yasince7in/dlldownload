"""Engine-independent autonomous production controller. Adapters must be supplied."""
import json, os, tempfile, time
from pathlib import Path

def run(plan, folder, generate, review, assemble, max_attempts=3,repair=None,resume=False,learning=None,review_model=''):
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
    import hashlib
    fingerprint=hashlib.sha256(json.dumps(plan,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    state["plan_hash"]=fingerprint
    accepted=[]
    checkpoint=folder/"progress.json"
    if checkpoint.exists():
        if not resume:raise ValueError("Use a new production folder")
        old=json.loads(checkpoint.read_text(encoding="utf-8"))
        if old.get("plan_hash")!=fingerprint:raise ValueError("Production plan changed")
        if old.get("status")=="completed":raise ValueError("Production already completed")
        for i,record in enumerate(old["scenes"]):
            if i>=len(scenes) or record["index"]!=i:raise ValueError("Invalid checkpoint")
            attempts=record["attempts"]
            if not attempts or not attempts[-1]["accepted"]:break
            clip=Path(attempts[-1]["clip"]).resolve(strict=True)
            if not clip.is_relative_to(folder.resolve()) or not clip.is_file() or not clip.stat().st_size:raise ValueError("Invalid saved clip")
            accepted.append(clip)
            state["scenes"].append(record)
    save()
    try:
        for i,scene in enumerate(scenes):
            if i<len(accepted):continue
            record={"index":i,"attempts":[]};state["scenes"].append(record)
            feedback=""
            verdict=None
            clip=None
            tried={}
            for attempt in range(max_attempts):
                work=Path(tempfile.mkdtemp(prefix=f"scene_{i:03d}_attempt_{attempt:02d}_",dir=folder))
                previous=accepted[-1] if accepted else None
                started=time.monotonic()
                repaired=repair(scene,work,clip,verdict) if repair and verdict is not None else None
                retry_scene=scene
                decision=None
                if verdict is not None and repaired is None:
                    from nova_smart_correction import correction
                    strategy=correction(verdict)
                    retry_scene={**scene,"original_reference":strategy["original_reference"]}
                    if learning and strategy["original_reference"]:
                        kind=scene.get("kind","cinematic")
                        defect="+".join(sorted(k for k,v in verdict.get("checks",{}).items() if v=="fail"))
                        options=["original","continuity"]
                        used=tried.setdefault(defect,set())
                        remaining=[s for s in options if s not in used]
                        chosen=learning.choose("wan",review_model,kind,defect,remaining or options)
                        used.add(chosen)
                        retry_scene["original_reference"]=chosen=="original"
                        decision=("wan",review_model,kind,defect,chosen)
                    if strategy["guidance"]:
                        feedback=(feedback+" "+strategy["guidance"]).strip()[:4000]
                clip=Path(repaired if repaired is not None else generate(retry_scene,work,previous,feedback))
                if not clip.is_file() or clip.stat().st_size==0:raise RuntimeError("Missing generated clip")
                generated=time.monotonic()
                verdict=review(scene,clip,accepted[-1] if accepted else None)
                reviewed=time.monotonic()
                if type(verdict.get("accepted")) is not bool or not isinstance(verdict.get("feedback"),str):
                    raise ValueError("Invalid reviewer response")
                if decision:learning.record(*decision,verdict["accepted"])
                feedback=verdict["feedback"][:4000]
                record["attempts"].append({"clip":str(clip),"accepted":verdict["accepted"],"feedback":feedback,"repair":repaired is not None,"checks":verdict.get("checks",{}),"quality_metrics":{k:verdict[k] for k in ("motion","audio","speech","failure_kind","av_alignment","lip_repair") if k in verdict},"strategy":decision[-1] if decision else None,"production_seconds":round(generated-started,3),"review_seconds":round(reviewed-generated,3)})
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
