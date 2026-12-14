import argparse
import json
import os
import tempfile
import time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlsplit

BASE="http://127.0.0.1:8001"

def request(path,payload=None):
    req=Request(BASE+path,data=None if payload is None else json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    with urlopen(req,timeout=60) as response:
        result=json.load(response)
    if result.get("code")!=200: raise RuntimeError(str(result.get("error")))
    return result["data"]

def generate(prompt,output,lyrics="[inst]",seconds=30,timeout=1800):
    if not prompt.strip() or not 10<=seconds<=180: raise ValueError("Invalid music settings")
    request("/health")
    task=request("/release_task",{"prompt":prompt,"lyrics":lyrics,"audio_duration":seconds,"inference_steps":8,"audio_format":"mp3"})["task_id"]
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        rows=request("/query_result",{"task_id_list":[task]})
        for row in rows:
            if row["task_id"]!=task: continue
            if row["status"]==2: raise RuntimeError("Music generation failed: "+str(row.get("result")))
            if row["status"]==1:
                items=json.loads(row["result"])
                path=items[0]["file"]
                parsed=urlsplit(path)
                if parsed.scheme or parsed.netloc or parsed.path!="/v1/audio": raise ValueError("Unexpected audio URL")
                output=Path(output)
                if output.suffix.lower()!=".mp3": raise ValueError("MP3 output required")
                output.parent.mkdir(parents=True,exist_ok=True)
                fd,tmp=tempfile.mkstemp(dir=output.parent)
                try:
                    with os.fdopen(fd,"wb") as f,urlopen(BASE+path,timeout=120) as response:
                        total=0
                        while True:
                            chunk=response.read(65536)
                            if not chunk: break
                            total+=len(chunk)
                            if total>100*1024*1024: raise ValueError("Audio too large")
                            f.write(chunk)
                    with open(tmp,"rb") as f: head=f.read(3)
                    if not (head==b"ID3" or len(head)>=2 and head[0]==255 and head[1]&224==224): raise ValueError("Invalid MP3")
                    os.replace(tmp,output)
                finally:
                    if os.path.exists(tmp): os.unlink(tmp)
                return output
        time.sleep(3)
    raise TimeoutError("Music generation timed out")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("prompt")
    p.add_argument("output")
    p.add_argument("--lyrics",default="[inst]")
    p.add_argument("--seconds",type=int,default=30)
    a=p.parse_args()
    print(generate(a.prompt,a.output,a.lyrics,a.seconds))
