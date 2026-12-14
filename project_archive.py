import json
from pathlib import Path
from continuity import fingerprint

def archive(root):
    root=Path(root).resolve()
    result=[]
    for manifest in root.glob("**/*.json"):
        if manifest.name not in ("progress.json","series.json","movie-mixed.json","movie-cinema.json","movie-mixed-cinema.json","series-mixed.json","series-cinema.json","series-mixed-cinema.json", "movie-effects.json","movie-effects-mixed.json","movie-effects-cinema.json","movie-effects-mixed-cinema.json","series-effects.json","series-effects-mixed.json","series-effects-cinema.json","series-effects-mixed-cinema.json"):
            continue
        if any(p.startswith("batch-") for p in manifest.relative_to(root).parts):
            continue
        try:
            data=json.loads(manifest.read_text(encoding="utf-8"))
            stem={"progress":"movie"}.get(manifest.stem,manifest.stem)
            movie=manifest.with_name(stem+".mp4")
            expected=data.get("movie_sha256") if manifest.stem=="progress" else data.get("output")
            if not isinstance(expected,str) or len(expected)!=64 or not movie.is_file() or not movie.resolve().is_relative_to(root):
                continue
            result.append({"id":movie.relative_to(root).as_posix(),"bytes":movie.stat().st_size,"modified":movie.stat().st_mtime})
        except (OSError,ValueError,AttributeError):
            continue
    return sorted(result,key=lambda x:x["modified"],reverse=True)

def resolve_movie(root,key):
    root=Path(root).resolve()
    if not isinstance(key,str) or key not in {x["id"] for x in archive(root)}:
        return None
    movie=(root/key).resolve()
    if not movie.is_relative_to(root): return None
    manifest=movie.with_suffix(".json")
    if movie.name=="movie.mp4": manifest=movie.with_name("progress.json")
    try:
        data=json.loads(manifest.read_text())
        expected=data.get("movie_sha256") if movie.name=="movie.mp4" else data.get("output")
        return movie if fingerprint(movie)==expected else None
    except (OSError,ValueError,AttributeError):
        return None
