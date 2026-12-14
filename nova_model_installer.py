"""Install explicitly configured model assets; no unverified default URLs."""
import hashlib
import shutil
import re
import tempfile
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlsplit

def digest(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def install(root,asset,opener=urlopen):
    root=Path(root).resolve()
    dest=(root/asset["path"]).resolve()
    if root not in dest.parents: raise ValueError("Invalid model path")
    checksum=asset["sha256"].lower()
    size=asset["size"]
    if not re.fullmatch("[0-9a-f]{64}",checksum) or type(size) is not int or size<=0:
        raise ValueError("Invalid asset metadata")
    url=asset["url"]
    if urlsplit(url).scheme!="https": raise ValueError("HTTPS required")
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.is_file() and dest.stat().st_size==size and digest(dest)==checksum:
        return {"status":"cached","path":str(dest)}
    if shutil.disk_usage(dest.parent).free<size+64*1024*1024:
        raise OSError("Insufficient disk space")
    temp=None
    try:
        with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f:
            temp=Path(f.name)
            h=hashlib.sha256()
            count=0
            with opener(url,timeout=60) as response:
                if urlsplit(response.geturl()).scheme!="https": raise ValueError("Unsafe redirect")
                while True:
                    block=response.read(1024*1024)
                    if not block: break
                    count+=len(block)
                    if count>size: raise ValueError("Asset exceeds expected size")
                    h.update(block)
                    f.write(block)
            if count!=size or h.hexdigest()!=checksum: raise ValueError("Model integrity check failed")
        temp.replace(dest)
        return {"status":"installed","path":str(dest)}
    finally:
        if temp is not None: temp.unlink(missing_ok=True)
