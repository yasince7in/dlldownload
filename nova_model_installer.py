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
    with model_lock(dest):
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


from contextlib import contextmanager

@contextmanager
def model_lock(dest):
    """OS releases the advisory lock on process exit; never unlink its inode."""
    import os
    lock=dest.with_name(dest.name+".download.lock")
    if lock.is_symlink():raise ValueError("Unsafe lock file")
    with lock.open("a+b") as handle:
        if os.name=="nt":
            import msvcrt
            if handle.seek(0,2)==0:
                handle.write(b"0")
                handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield

def install_resumable(root,asset,opener=urlopen,progress=None):
    """Resume a pinned asset; publish only after complete hash verification."""
    from urllib.request import Request
    root=Path(root).resolve()
    dest=(root/asset["path"]).resolve()
    checksum=asset["sha256"].lower()
    size=asset["size"]
    url=asset["url"]
    if root not in dest.parents or not re.fullmatch("[0-9a-f]{64}",checksum) or type(size) is not int or size<=0 or urlsplit(url).scheme!="https":
        raise ValueError("Invalid asset metadata")
    dest.parent.mkdir(parents=True,exist_ok=True)
    def notify(status,count):
        if progress:
            try:progress({"path":asset["path"],"status":status,"bytes":count,"total":size})
            except Exception:pass
    part=dest.with_name(dest.name+"."+checksum+".part")
    with model_lock(dest):
        if dest.is_file() and dest.stat().st_size==size and digest(dest)==checksum:
            notify("cached",size)
            return {"status":"cached","path":str(dest)}
        if part.is_symlink():raise ValueError("Unsafe partial file")
        offset=part.stat().st_size if part.exists() else 0
        if offset>size:
            part.unlink()
            offset=0
        if shutil.disk_usage(dest.parent).free<size-offset+64*1024*1024:
            raise OSError("Insufficient disk space")
        notify('downloading',offset)
        if offset<size:
            request=Request(url,headers={"Range":f"bytes={offset}-"} if offset else {})
            with opener(request,timeout=60) as response:
                if urlsplit(response.geturl()).scheme!="https":raise ValueError("Unsafe redirect")
                status=response.getcode()
                if offset and status==206:
                    if response.headers.get("Content-Range")!=f"bytes {offset}-{size-1}/{size}":
                        raise ValueError("Invalid resume range")
                elif status==200:
                    offset=0
                    if shutil.disk_usage(dest.parent).free+(part.stat().st_size if part.exists() else 0)<size+64*1024*1024:raise OSError("Insufficient disk space")
                else:raise ValueError("Unexpected download status")
                with part.open("ab" if offset else "wb") as out:
                    count=offset
                    while True:
                        block=response.read(1024*1024)
                        if not block:break
                        count+=len(block)
                        if count>size:raise ValueError("Asset exceeds expected size")
                        out.write(block)
                        notify('downloading',count)
        if part.stat().st_size!=size:raise OSError("Incomplete download; partial retained")
        notify('verifying',size)
        if digest(part)!=checksum:
            part.unlink()
            raise ValueError("Model integrity check failed")
        part.replace(dest)
        notify('installed',size)
        return {"status":"installed","path":str(dest)}



def install_with_retry(root,asset,opener=urlopen,attempts=3,sleep=None,progress=None):
    """Retry transient transport failures only; never retry integrity errors."""
    import time
    from urllib.error import HTTPError,URLError
    from http.client import IncompleteRead,RemoteDisconnected
    if type(attempts) is not int or not 1<=attempts<=5:
        raise ValueError("Invalid retry limit")
    sleep=sleep or time.sleep
    for attempt in range(attempts):
        try:
            return install_resumable(root,asset,opener,progress=progress)
        except HTTPError as exc:
            if exc.code not in (408,429,500,502,503,504):raise
            if attempt+1==attempts:raise
        except (URLError,TimeoutError,ConnectionError,IncompleteRead,RemoteDisconnected):
            if attempt+1==attempts:raise
        except OSError as exc:
            if str(exc)!="Incomplete download; partial retained" or attempt+1==attempts:raise
        sleep(min(2**attempt,8))
