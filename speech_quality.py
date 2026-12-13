"""Optional local Whisper dialogue check; not a voice identity or lip-sync metric."""
import re
import unicodedata
from pathlib import Path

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
    from faster_whisper import WhisperModel
    model = WhisperModel(str(model_path), device=device, compute_type="int8" if device=="cpu" else "float16", local_files_only=True)
    segments, _ = model.transcribe(str(audio), language="tr", beam_size=5)
    transcript = " ".join(s.text.strip() for s in segments)
    error = word_error(expected, transcript)
    return {"transcript":transcript,"word_error_rate":error,"dialogue_pass":error<=max_wer}
