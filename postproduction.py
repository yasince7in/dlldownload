import json
from pathlib import Path
from continuity import fingerprint
from soundtrack import finish_soundtrack
from cinema import finish

def postproduce(config,movie):
    movie=finish_soundtrack(config,movie)
    settings=config.get("cinema")
    if settings is None: return movie
    if not isinstance(settings,dict): raise ValueError("Invalid cinema settings")
    output=Path(movie).with_name(Path(movie).stem+"-cinema.mp4")
    manifest=output.with_suffix(".json")
    inputs={"source":fingerprint(movie),"settings":settings}
    if output.exists():
        if not manifest.is_file() or json.loads(manifest.read_text()) != dict(inputs,output=fingerprint(output)):
            raise RuntimeError("Unverified cinema output")
        return output
    finish(movie,output,settings.get("preset","natural"),settings.get("height",1080))
    temp=manifest.with_suffix(".tmp")
    temp.write_text(json.dumps(dict(inputs,output=fingerprint(output))),encoding="utf-8")
    temp.replace(manifest)
    return output
