"""Optional local Whisper dialogue check; not a voice identity or lip-sync metric."""
import re
import unicodedata
from pathlib import Path
from functools import lru_cache
from threading import Lock

_MODEL_LOCK = Lock()

@lru_cache(maxsize=1)
def load_model(path, device):
    from faster_whisper import WhisperModel
    return WhisperModel(path, device=device, compute_type="int8" if device=="cpu" else "float16", local_files_only=True)

def release_model():
    with _MODEL_LOCK:
        load_model.cache_clear()

def words(text):
    text = unicodedata.normalize("NFC", text).replace("I", "ı").replace("İ", "i").lower()
    return re.findall(r"[^\W_]+", text, flags=re.UNICODE)

def word_error(expected, actual):
    a,b = words(expected),words(actual)
    if not a:
        raise ValueError("Expected dialogue is empty")
    row = list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nxt = [i]
        for j,y in enumerate(b,1):
            nxt.append(min(row[j]+1,nxt[-1]+1,row[j-1]+(x!=y)))
        row = nxt
    return row[-1]/len(a)

def check_dialogue(audio, expected, model_path, max_wer=0.15, device="cpu"):
    if not 0 <= max_wer <= 1:
        raise ValueError("Invalid word error threshold")
    audio = Path(audio).resolve(strict=True)
    model_path = Path(model_path).resolve(strict=True)
    if device not in ("cpu", "cuda"):
        raise ValueError("Choose cpu or cuda")
    with _MODEL_LOCK:
        model = load_model(str(model_path), device)
        segments, _ = model.transcribe(str(audio), language="tr", beam_size=5)
        transcript = " ".join(s.text.strip() for s in segments)
    error = word_error(expected, transcript)
    return {"transcript":transcript,"word_error_rate":error,"dialogue_pass":error<=max_wer}
