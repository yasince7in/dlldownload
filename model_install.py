"""Download operator-selected model assets with mandatory SHA-256 verification."""
import argparse
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

def install_asset(root, asset, opener=urlopen):
    root=Path(root).resolve()
    name=asset["name"]
    digest=asset["sha256"].lower()
    url=asset["url"]
    size=asset["bytes"]
    if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,180}",name):
        raise ValueError("Invalid asset filename")
    if not re.fullmatch(r"[0-9a-f]{64}",digest) or type(size) is not int or not 0<size<=200*1024**3:
        raise ValueError("Invalid asset checksum or size")
    if urlsplit(url).scheme!="https":
        raise ValueError("HTTPS required")
    root.mkdir(parents=True,exist_ok=True)
    target=root/name
    if target.is_symlink(): raise ValueError("Symlink destination")
    def verify(path):
        h=hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
        return path.stat().st_size==size and h.hexdigest()==digest
    if target.exists():
        if verify(target): return target
        raise ValueError("Existing asset differs")
    with tempfile.TemporaryDirectory(dir=root) as d:
        stage=Path(d)/"download"
        total=0
        with opener(url,timeout=60) as response, stage.open("wb") as f:
            if urlsplit(response.geturl()).scheme!="https": raise ValueError("Insecure redirect")
            while True:
                chunk=response.read(1024*1024)
                if not chunk: break
                total+=len(chunk)
                if total>size: raise ValueError("Asset exceeds expected size")
                f.write(chunk)
        if not verify(stage): raise ValueError("Asset verification failed")
        os.link(stage,target)
    return target

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("--root",type=Path,default=Path("models.local"))
    a=p.parse_args()
    for asset in json.loads(a.manifest.read_text(encoding="utf-8")):
        print(install_asset(a.root,asset))
