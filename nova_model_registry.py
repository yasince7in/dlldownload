"""Resolve public model assets at immutable Hugging Face revisions."""
import json
import re
from urllib.parse import quote
from urllib.request import urlopen
from nova_model_installer import install

def resolve(repo,revision,filename,destination,opener=urlopen):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo) or not re.fullmatch(r"[0-9a-f]{40}",revision):
        raise ValueError("Repository and pinned commit required")
    if not filename.endswith(".safetensors") or any(p in ("",".","..") for p in filename.split("/")):
        raise ValueError("Invalid model filename")
    base="https://huggingface.co"
    with opener(f"{base}/api/models/{repo}/revision/{revision}?blobs=true",timeout=60) as response:
        metadata=json.load(response)
    if metadata.get("sha")!=revision: raise ValueError("Revision mismatch")
    for item in metadata.get("siblings",[]):
        if item.get("rfilename")==filename:
            lfs=item.get("lfs") or {}
            checksum=lfs.get("sha256")
            size=lfs.get("size",item.get("size"))
            if not isinstance(checksum,str) or not re.fullmatch("[0-9a-f]{64}",checksum) or type(size) is not int or size<=0:
                raise ValueError("Missing verified model metadata")
            return {"url":f"{base}/{repo}/resolve/{revision}/{quote(filename,safe='/')}","path":destination,"size":size,"sha256":checksum}
    raise ValueError("Model asset not found")

def install_model(root,entry):
    return install(root,resolve(entry["repo"],entry["revision"],entry["filename"],entry["destination"]))
