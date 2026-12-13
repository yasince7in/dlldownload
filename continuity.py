"""Validate continuity metadata before rendering; not a visual identity detector."""
import hashlib
from pathlib import Path

def fingerprint(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else _legacy(f)

def _legacy(f):
    h = hashlib.sha256()
    for chunk in iter(lambda: f.read(65536), b""):
        h.update(chunk)
    return h.hexdigest()

def validate_continuity(character, scenes):
    if not isinstance(character, dict) or not isinstance(scenes, list) or not scenes:
        raise ValueError("Character and scenes required")
    keys = ("character_id", "appearance", "wardrobe", "voice_model")
    for key in keys:
        if not isinstance(character.get(key), str) or not character[key].strip():
            raise ValueError("Missing character field: " + key)
    refs = character.get("references")
    if not isinstance(refs, list) or not refs:
        raise ValueError("Reference images required")
    hashes = [fingerprint(p) for p in refs]
    voice_hash = fingerprint(character["voice_model"])
    for scene in scenes:
        if not isinstance(scene, dict):
            raise ValueError("Invalid scene")
        for key in keys:
            if scene.get(key) != character[key]:
                raise ValueError("Continuity mismatch: " + key)
        if not isinstance(scene.get("dialogue"), str):
            raise ValueError("Explicit dialogue required")
    return {"reference_sha256": hashes, "voice_sha256": voice_hash, "scene_count": len(scenes), "visual_identity_verified": False, "lip_sync_verified": False}
