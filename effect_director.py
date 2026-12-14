"""Suggest local Foley assets from Turkish scene descriptions, without remote APIs."""
import math
import re
import unicodedata
from pathlib import Path

RULES={
    "rain":("yağmur","sağanak"),
    "wind":("rüzgar","rüzgâr","fırtına"),
    "traffic":("trafik","korna"),
    "footsteps":("ayak sesi","adım sesi","yürür","yürüyor"),
    "door":("kapıyı aç","kapıyı kapat","kapı aç","kapı kapan"),
    "thunder":("gök gürültüsü","şimşek"),
    "crowd":("kalabalık","alkış"),
    "phone":("telefon çal","telefon zili"),
}
def normalize(text):
    return unicodedata.normalize("NFC",text.replace("I","ı").replace("İ","i").lower())

def plan(scenes,library,generate_missing=False):
    root=Path(library).resolve()
    if generate_missing:
        root.mkdir(parents=True,exist_ok=True)
    result=[]
    offset=0.0
    for scene in scenes:
        duration=float(scene["duration"])
        if not math.isfinite(duration) or not 0<duration<=3600:
            raise ValueError("Invalid scene duration")
        text=normalize(scene.get("visual",scene.get("prompt","")))
        for key,phrases in RULES.items():
            if not any(re.search(r"(?<!\w)"+re.escape(phrase),text) for phrase in phrases):
                continue
            asset=root/(key+".wav")
            if generate_missing and not asset.exists() and not asset.is_symlink():
                from effect_synth import KINDS,synthesize
                if key in KINDS:
                    try:
                        synthesize(key,asset,seconds=3)
                    except FileExistsError:
                        pass
            if asset.is_file() and asset.resolve().is_relative_to(root):
                result.append({"file":str(asset),"start":round(offset+min(0.2,duration/2),3),"gain":0.12,"duration":round(duration-min(0.2,duration/2),6)})
        offset+=duration
    if len(result)>320:
        raise ValueError("More than 320 effects; split into separate mixes")
    return result
