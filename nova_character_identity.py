"""Character identity manifests; reference integrity is not visual identity verification."""
import hashlib
import json
from pathlib import Path

def fingerprint(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1048576),b""): h.update(chunk)
    return h.hexdigest()

def register(name,description,wardrobe,reference,voice_id):
    if any(not isinstance(v,str) or not v.strip() for v in (name,description,wardrobe,voice_id)):
        raise ValueError("Incomplete character identity")
    path=Path(reference).resolve()
    if path.suffix.lower() not in (".png",".jpg",".jpeg",".webp") or not path.is_file():
        raise ValueError("Missing reference image")
    return {"name":name,"description":description,"wardrobe":wardrobe,"reference":str(path),"reference_sha256":fingerprint(path),"voice_id":voice_id}

def scene_inputs(identity,action,previous_frame=None):
    if fingerprint(identity["reference"])!=identity["reference_sha256"]:
        raise ValueError("Character reference changed")
    if not isinstance(action,str) or not action.strip(): raise ValueError("Missing scene action")
    if previous_frame is not None and not Path(previous_frame).is_file(): raise ValueError("Missing continuity frame")
    return {"prompt":f'{identity["description"]}. Wearing {identity["wardrobe"]}. Preserve facial identity, hairstyle and clothing. {action}',"reference":identity["reference"],"initial_frame":str(previous_frame) if previous_frame else identity["reference"],"voice_id":identity["voice_id"]}

def save(identity,path):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding="utf-8")
