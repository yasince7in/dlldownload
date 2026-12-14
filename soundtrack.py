"""Optional final soundtrack with content verification."""
import json
from pathlib import Path
from continuity import fingerprint
from sound_mix import mix

def finish_soundtrack(config, movie, mixer=mix):
    movie=Path(movie)
    if not config.get("soundtrack"):
        return movie
    music=Path(config["soundtrack"]).resolve(strict=True)
    output=movie.with_name(movie.stem+"-mixed.mp4")
    manifest=output.with_suffix(".json")
    inputs={"movie":fingerprint(movie),"music":fingerprint(music)}
    if output.exists():
        if not manifest.is_file() or json.loads(manifest.read_text()) != dict(inputs,output=fingerprint(output)):
            raise RuntimeError("Unverified soundtrack output")
        return output
    mixer(movie,music,output)
    temp=manifest.with_suffix(".tmp")
    temp.write_text(json.dumps(dict(inputs,output=fingerprint(output))),encoding="utf-8")
    temp.replace(manifest)
    return output
