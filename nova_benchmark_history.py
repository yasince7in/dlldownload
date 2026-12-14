"""Local benchmark history, separate from visual quality acceptance."""
import json
import sqlite3
import time

class BenchmarkHistory:
    def __init__(self,path):
        self.path=str(path)
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS benchmarks (id INTEGER PRIMARY KEY, hardware TEXT NOT NULL, model_revision TEXT NOT NULL, created REAL NOT NULL, report TEXT NOT NULL)")
            db.execute("CREATE INDEX IF NOT EXISTS benchmark_lookup ON benchmarks(hardware,model_revision,created)")
    def record(self,hardware,model_revision,report):
        if not hardware or not model_revision:raise ValueError("Hardware and model revision required")
        if report.get("status")!="completed" or not report.get("attempts"):raise ValueError("No completed benchmark attempts")
        payload=json.dumps(report,allow_nan=False)
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO benchmarks(hardware,model_revision,created,report) VALUES(?,?,?,?)",(hardware,model_revision,time.time(),payload))
    def latest(self,hardware,model_revision):
        with sqlite3.connect(self.path) as db:
            row=db.execute("SELECT created,report FROM benchmarks WHERE hardware=? AND model_revision=? ORDER BY created DESC,id DESC LIMIT 1",(hardware,model_revision)).fetchone()
        return {"created":row[0],"report":json.loads(row[1])} if row else None
