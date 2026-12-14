from copy import deepcopy
from pathlib import Path

def split(plan,profiles,folder,piper="piper",builder=None):
    if builder is None:
        from animation_dialogue import build_dialogue
        builder=build_dialogue
    result=deepcopy(plan);result["scenes"]=[]
    for i,scene in enumerate(plan["scenes"]):
        lines=scene.get("dialogue",[])
        if not lines:
            remaining=float(scene["seconds"])
            if not 1<=remaining<=150:raise ValueError("Invalid scene duration")
            count=__import__("math").ceil(remaining/5)
            for j in range(count):
                shot=deepcopy(scene);shot["seconds"]=remaining/count
                shot["scene_group"]=i
                if j:shot["continuity"]=True
                result["scenes"].append(shot)
            continue
        for j,line in enumerate(lines):
            words=line["text"].split()
            if not words:raise ValueError("Empty dialogue")
            pending=[words]
            k=0
            while pending:
                chunk=pending.pop(0)
                cue={**line,"text":" ".join(chunk),"pause":0}
                timeline=builder([cue],profiles,Path(folder)/str(i)/str(j)/str(k),piper=piper)
                k+=1
                if timeline["duration"]>4.7:
                    if len(chunk)==1:raise ValueError("Single word exceeds shot limit")
                    mid=len(chunk)//2
                    pending=[chunk[:mid],chunk[mid:]]+pending
                    continue
                shot=deepcopy(scene)
                shot["dialogue"]=[cue]
                shot["seconds"]=max(1,min(5,timeline["duration"]+.25))
                shot["scene_group"]=i
                shot["speaker"]=line["character"]
                prior=result["scenes"][-1] if result["scenes"] else {}
                shot["continuity"]=prior.get("speaker")==shot["speaker"] and (j>0 or k>1)
                shot["camera"]="Reverse-angle close-up of "+shot["speaker"] if not shot["continuity"] else "Continue the same speaker close-up"
                result["scenes"].append(shot)
                if len(result["scenes"])>30:raise ValueError("Production exceeds 30 shots")
    if not 1<=len(result["scenes"])<=30:raise ValueError("Invalid shot count")
    return result
