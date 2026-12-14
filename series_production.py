"""Run long local productions in bounded batches."""
import argparse
import hashlib
import json
from pathlib import Path
from project_pipeline import run_project
from final_movie import assemble_movie
from continuity import fingerprint
from postproduction import postproduce

def produce_series(config, workspace, produce=run_project, assemble=assemble_movie):
    scenes=config["scenes"]
    if not isinstance(scenes,list) or not scenes:
        raise ValueError("Expected nonempty scenes")
    signature=hashlib.sha256(json.dumps(config,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    root=Path(workspace).resolve()/signature
    root.mkdir(parents=True,exist_ok=True)
    lock=root/"series.lock"
    with lock.open("x"):
        pass
    try:
        movies=[]
        for start in range(0,len(scenes),100):
            batch=dict(config,scenes=scenes[start:start+100])
            batch.pop("soundtrack",None)
            batch.pop("cinema",None)
            batch.pop("effects",None)
            result=produce(batch,root/f"batch-{start//100:05}")
            if result.get("completed") is not True:
                return {"completed":False,"failed_batch":start//100,"detail":result}
            movies.append(Path(result["movie"]))
        final=root/"series.mp4"
        manifest=root/"series.json"
        inputs=[fingerprint(p) for p in movies]
        if final.exists():
            if not manifest.is_file() or json.loads(manifest.read_text()) != {"inputs":inputs,"output":fingerprint(final)}:
                raise RuntimeError("Unverified series output")
        else:
            assemble(movies,final)
            temp=root/"series.tmp"
            temp.write_text(json.dumps({"inputs":inputs,"output":fingerprint(final)}),encoding="utf-8")
            temp.replace(manifest)
        final=postproduce(config,final)
        return {"completed":True,"movie":str(final),"batches":len(movies)}
    finally:
        lock.unlink()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config",type=Path)
    p.add_argument("workspace",type=Path)
    a=p.parse_args()
    result=produce_series(json.loads(a.config.read_text(encoding="utf-8")),a.workspace)
    print(json.dumps(result,ensure_ascii=False))
    raise SystemExit(0 if result["completed"] else 1)
