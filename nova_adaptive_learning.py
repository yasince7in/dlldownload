import sqlite3
from pathlib import Path

class Learning:
    def __init__(self,path):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS strategy_outcomes (engine TEXT, model TEXT, kind TEXT, defect TEXT, strategy TEXT, accepted INTEGER CHECK(accepted IN (0,1)))")
    def record(self,engine,model,kind,defect,strategy,accepted):
        if type(accepted) is not bool:raise ValueError("Invalid outcome")
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO strategy_outcomes VALUES(?,?,?,?,?,?)",(engine,model,kind,defect,strategy,int(accepted)))
    def choose(self,engine,model,kind,defect,options):
        if not options:raise ValueError("No strategies")
        with sqlite3.connect(self.path) as db:
            rows=db.execute("SELECT strategy,COUNT(*),SUM(accepted) FROM strategy_outcomes WHERE engine=? AND model=? AND kind=? AND defect=? GROUP BY strategy",(engine,model,kind,defect)).fetchall()
        scores={s:(wins+1)/(n+2) for s,n,wins in rows}
        return max(options,key=lambda s:scores.get(s,.5))
