import re,unicodedata
from pathlib import Path

def tokens(text):
    text=unicodedata.normalize("NFC",text).replace("I","ı").replace("İ","i").lower()
    return re.findall(r"[^\W_]+",text,flags=re.UNICODE)

def compare(expected,actual):
    a,b=tokens(expected),tokens(actual)
    if not a:raise ValueError("Expected dialogue is empty")
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nxt=[i]
        for j,y in enumerate(b,1):
            nxt.append(min(row[j]+1,nxt[-1]+1,row[j-1]+(x!=y)))
        row=nxt
    return {"expected":expected,"transcript":actual,"word_error_rate":row[-1]/len(a)}

class SpeechReviewer:
    def __init__(self,model_dir,device="cpu",compute_type="int8"):
        from faster_whisper import WhisperModel
        path=Path(model_dir)
        if not path.is_dir():raise ValueError("Local Whisper model directory required")
        self.model=WhisperModel(str(path.resolve()),device=device,compute_type=compute_type,local_files_only=True)
    def review(self,video,dialogue,language="tr",threshold=.2):
        if not 0<=threshold<=1:raise ValueError("Invalid threshold")
        expected=" ".join(line["text"] for line in dialogue)
        segments,_=self.model.transcribe(str(video),language=language,beam_size=5,vad_filter=True,condition_on_previous_text=False)
        segments=list(segments)
        actual=" ".join(s.text.strip() for s in segments)
        result=compare(expected,actual)
        result["speech_intervals"]=[{"start":round(float(s.start),3),"end":round(float(s.end),3),"text":s.text.strip()} for s in segments if hasattr(s,"start") and hasattr(s,"end")]
        result["verification_status"]="verified" if tokens(actual) else "no_speech_detected"
        result["accepted"]=bool(tokens(actual)) and result["word_error_rate"]<=threshold
        result["feedback"]="" if result["accepted"] else ("No intelligible speech detected; regenerate audio." if not tokens(actual) else "Speech transcription differs from intended dialogue; verify pronunciation and regenerate audio.")
        return result
