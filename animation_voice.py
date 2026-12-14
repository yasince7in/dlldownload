"""Local Piper voice synthesis with pinned model and configuration hashes."""
import hashlib
import json
import subprocess
import tempfile
import wave
from pathlib import Path

def digest(path):
    h=hashlib.sha256()
    with open(path,"rb") as stream:
        for chunk in iter(lambda:stream.read(1048576),b""):
            h.update(chunk)
    return h.hexdigest()

def synthesize(text,profile,output,piper="piper"):
    if not isinstance(text,str) or not text.strip() or len(text)>5000:
        raise ValueError("Invalid dialogue")
    model=Path(profile["model"]).resolve(strict=True)
    config=Path(profile["config"]).resolve(strict=True)
    for path,key in [(model,"model_sha256"),(config,"config_sha256")]:
        if digest(path)!=profile[key]:
            raise ValueError("Voice identity checksum mismatch")
    speaker=profile.get("speaker",0)
    speed=profile.get("length_scale",1.0)
    if type(speaker) is not int or speaker<0 or type(speed) not in (float,int) or not 0.5<=speed<=2:
        raise ValueError("Invalid voice settings")
    output=Path(output).resolve()
    if output.exists() or output.suffix.lower()!=".wav":
        raise ValueError("Expected new WAV")
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        temp=Path(folder)/"voice.wav"
        subprocess.run([piper,"--model",str(model),"--config",str(config),"--speaker",str(speaker),"--length_scale",str(speed),"--output_file",str(temp)],input=text+"\n",text=True,encoding="utf-8",check=True,timeout=180)
        with wave.open(str(temp),"rb") as audio:
            if not audio.getnframes(): raise ValueError("Empty speech")
            duration=audio.getnframes()/audio.getframerate()
        temp.replace(output)
    return {"file":str(output),"duration":duration}

def voice_key(text,profile):
    identity={k:profile[k] for k in ("model_sha256","config_sha256")}
    identity.update(speaker=profile.get("speaker",0),length_scale=profile.get("length_scale",1.0),text=text)
    return hashlib.sha256(json.dumps(identity,sort_keys=True,ensure_ascii=False).encode("utf-8")).hexdigest()
