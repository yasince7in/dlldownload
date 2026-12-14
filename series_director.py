"""Plan long stories chapter by chapter using the local director."""
import argparse
import json
from pathlib import Path
from local_ai import generate

def plan_series(chapters, character, voice, cast=None, director=generate):
    if not isinstance(chapters,list) or not chapters:
        raise ValueError("Provide at least one chapter")
    scenes=[]
    for chapter in chapters:
        if not isinstance(chapter,str) or not chapter.strip():
            raise ValueError("Empty chapter")
        previous = scenes[-1] if scenes else None
        context = chapter if previous is None else (
            "Continue from the preceding shot without repeating it. Previous shot: "
            + json.dumps(previous,ensure_ascii=False) + "\nNext chapter: " + chapter)
        result=director(context,character,voice,cast=cast)
        for scene in result["scenes"]:
            scenes.append(dict(scene,id=len(scenes)+1))
    # Production engine currently accepts 100 scenes per project.
    return {"version":2,"character":character,"voice":voice,
            "scenes":scenes,"production_batches":[scenes[i:i+100] for i in range(0,len(scenes),100)]}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    data=json.loads(a.input.read_text(encoding="utf-8"))
    result=plan_series(data["chapters"],data["character"],data["voice"],data.get("cast"))
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
