"""Build character manifests with reference image fingerprints."""
import argparse
import hashlib
import json
from pathlib import Path

def manifest(name, appearance, voice, references):
    if not all(s.strip() for s in (name, appearance, voice)):
        raise ValueError("Name, appearance and voice are required")
    items = []
    for reference in references:
        path = Path(reference)
        if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            raise ValueError("Unsupported reference extension")
        digest = hashlib.sha256()
        with path.open("rb") as source:
            for chunk in iter(lambda: source.read(65536), b""):
                digest.update(chunk)
        items.append({"filename": path.name, "sha256": digest.hexdigest()})
    return {"version": 1, "name": name, "appearance": appearance,
            "voice": voice, "references": items}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--name", required=True)
    p.add_argument("--appearance", required=True)
    p.add_argument("--voice", required=True)
    p.add_argument("references", nargs="*")
    a = p.parse_args()
    print(json.dumps(manifest(a.name, a.appearance, a.voice, a.references), ensure_ascii=False, indent=2))
