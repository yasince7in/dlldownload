import sqlite3,json
from pathlib import Path

class HardwareMemory:
    def __init__(self,path):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS hardware_runs (hardware TEXT, model TEXT, width INTEGER, height INTEGER, seconds REAL, outcome TEXT, gpu TEXT)")
    def record(self,hardware,model,event):
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO hardware_runs VALUES(?,?,?,?,?,?,?)",(hardware,model,event["width"],event["height"],event["seconds"],event["outcome"],json.dumps(event["gpu"],allow_nan=False)))
    def profiles(self,hardware,model):
        with sqlite3.connect(self.path) as db:
            rows=db.execute("SELECT width,height,COUNT(*),SUM(outcome='rendered'),AVG(CASE WHEN outcome='rendered' THEN seconds END),SUM(outcome='oom') FROM hardware_runs WHERE hardware=? AND model=? GROUP BY width,height ORDER BY width*height DESC",(hardware,model)).fetchall()
        return [dict(width=w,height=h,attempts=n,rendered=s,mean_seconds=t,oom_attempts=o) for w,h,n,s,t,o in rows]

    def record_quality(self,hardware,model,width,height,accepted,checks):
        if type(accepted) is not bool:
            raise ValueError("Invalid quality verdict")
        if width<=0 or height<=0:
            raise ValueError("Invalid resolution")
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS quality_runs (hardware TEXT, model TEXT, width INTEGER, height INTEGER, accepted INTEGER, checks TEXT)")
            db.execute("INSERT INTO quality_runs VALUES(?,?,?,?,?,?)",(hardware,model,width,height,int(accepted),json.dumps(checks,allow_nan=False)))

    def quality_profiles(self,hardware,model):
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS quality_runs (hardware TEXT, model TEXT, width INTEGER, height INTEGER, accepted INTEGER, checks TEXT)")
            rows=db.execute("SELECT width,height,COUNT(*),SUM(accepted) FROM quality_runs WHERE hardware=? AND model=? GROUP BY width,height",(hardware,model)).fetchall()
        return [dict(width=w,height=h,reviewed=n,accepted=a) for w,h,n,a in rows]
