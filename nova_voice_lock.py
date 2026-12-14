import json
from pathlib import Path
from animation_voice import synthesize
from animation_audio import mux
from nova_spoken_film import duration
import re

def profile(root,key):
    if not isinstance(key,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",key):
        raise ValueError("Geçersiz ses profili")
    root=Path(root).resolve()
    data=json.loads((root/(key+".json")).read_text(encoding="utf-8"))
    for field in ("model","config"):
        path=(root/data[field]).resolve(strict=True)
        if not path.is_relative_to(root):raise ValueError("Ses dosyası klasör dışında")
        data[field]=str(path)
    return data

def speak(video,output,text,voice,root,work,piper="piper",sync=None):
    settings=profile(root,voice)
    audio=synthesize(text,settings,Path(work)/"dialogue.wav",piper=piper)
    seconds=duration(video)
    if audio["duration"]>seconds:
        raise ValueError("Konuşma video süresini aşıyor; daha kısa diyalog veya uzun sahne seçin")
    if sync is not None:
        video=sync(video,Path(audio["file"]),Path(work)/"synced.mp4")
        if abs(duration(video)-seconds)>0.1: raise ValueError("Dudak senkronu süreyi değiştirdi")
    return mux(video,output,[{"file":audio["file"],"start":0}],seconds)
