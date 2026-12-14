import sqlite3,json
from pathlib import Path

class Memory:
    def __init__(self,path):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS experience (id INTEGER PRIMARY KEY, engine TEXT NOT NULL, model TEXT NOT NULL, kind TEXT NOT NULL, accepted INTEGER NOT NULL, feedback TEXT NOT NULL, scene TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP)")
            db.execute("CREATE INDEX IF NOT EXISTS experience_scope ON experience(engine,model,kind,id)")
    def record(self,engine,model,scene,verdict):
        if type(verdict.get("accepted")) is not bool:raise ValueError("Invalid verdict")
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO experience(engine,model,kind,accepted,feedback,scene) VALUES(?,?,?,?,?,?)",(engine,model,scene.get("kind","cinematic"),int(verdict["accepted"]),verdict["feedback"][:4000],json.dumps(scene,ensure_ascii=False)))
    def lessons(self,engine,model,kind="cinematic",limit=5):
        if type(limit) is not int or not 1<=limit<=20:raise ValueError("Invalid limit")
        with sqlite3.connect(self.path) as db:
            rows=db.execute("SELECT DISTINCT feedback FROM experience WHERE engine=? AND model=? AND kind=? AND accepted=0 AND feedback<>'' ORDER BY id DESC LIMIT ?",(engine,model,kind,limit)).fetchall()
        return [r[0] for r in rows]
