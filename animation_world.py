"""Persistent asset registry for Nova Animation; independent of Cinema."""
import sqlite3
import hashlib
import json
from pathlib import Path

class World:
    def __init__(self, database):
        self.db=sqlite3.connect(database)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS assets(
          id TEXT PRIMARY KEY, kind TEXT NOT NULL, path TEXT NOT NULL,
          sha256 TEXT NOT NULL, metadata TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS episodes(
          id TEXT PRIMARY KEY, timeline TEXT NOT NULL);
        """)
    def register(self, key, kind, path, metadata):
        if not isinstance(key,str) or not key.strip() or kind not in ("character","location","prop","motion","voice"):
            raise ValueError("Invalid asset identity")
        path=Path(path).resolve(strict=True)
        with path.open("rb") as f:
            h=hashlib.sha256()
            for chunk in iter(lambda:f.read(1048576),b""): h.update(chunk)
        row=(key,kind,str(path),h.hexdigest(),json.dumps(metadata,sort_keys=True,allow_nan=False))
        with self.db:
            old=self.db.execute("SELECT * FROM assets WHERE id=?",(key,)).fetchone()
            if old and old!=row: raise ValueError("Asset identity is immutable; register a new version")
            self.db.execute("INSERT OR IGNORE INTO assets VALUES(?,?,?,?,?)",row)
        return row[3]
    def save_episode(self,key,shots):
        if not isinstance(shots,list) or not shots: raise ValueError("Missing shots")
        with self.db:
            for shot in shots:
                for asset in shot["assets"]:
                    if not self.db.execute("SELECT 1 FROM assets WHERE id=?",(asset,)).fetchone():
                        raise ValueError("Unknown asset: "+asset)
            self.db.execute("INSERT INTO episodes VALUES(?,?)",(key,json.dumps(shots,allow_nan=False)))
    def close(self):
        self.db.close()
