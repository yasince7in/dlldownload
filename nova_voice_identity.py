"""Local speaker verification. Model contract: 16 kHz mono [1,T] -> embedding tensor."""
import subprocess,math
from pathlib import Path

def similarity(a,b):
    a,b=list(a),list(b)
    if not a or len(a)!=len(b) or not all(math.isfinite(x) for x in a+b):
        raise ValueError("Invalid embeddings")
    norm=math.sqrt(sum(x*x for x in a)*sum(y*y for y in b))
    if norm<=0:raise ValueError("Zero embedding")
    return max(-1.,min(1.,sum(x*y for x,y in zip(a,b))/norm))

class VoiceIdentity:
    def __init__(self,model_path,device="cpu",ffmpeg="ffmpeg"):
        import torch
        self.torch=torch
        self.device=device
        self.ffmpeg=ffmpeg
        self.model=torch.jit.load(str(Path(model_path).resolve()),map_location=device).eval()
    def embedding(self,source,start=0,seconds=5):
        if not 0<=start or not 1<=seconds<=15:raise ValueError("Invalid audio window")
        raw=subprocess.check_output([self.ffmpeg,"-nostdin","-v","error","-ss",str(start),"-i",str(source),"-t",str(seconds),"-map","0:a:0","-ac","1","-ar","16000","-f","f32le","-"],timeout=60)
        if len(raw)<64000:raise ValueError("At least one second of audio required")
        waveform=self.torch.frombuffer(bytearray(raw),dtype=self.torch.float32).reshape(1,-1).to(self.device)
        if waveform.square().mean().item()<1e-6:raise ValueError("Audio window too quiet")
        with self.torch.inference_mode():
            return self.model(waveform).flatten().cpu().tolist()
    def review(self,reference,clip,*,threshold,start=0,seconds=5):
        if not 0<threshold<1:raise ValueError("Calibrated threshold required")
        score=similarity(self.embedding(reference),self.embedding(clip,start,seconds))
        return {"accepted":score>=threshold,"similarity":score,"feedback":"" if score>=threshold else "Speaker embedding differs from reference; check voice profile and regenerate dialogue."}
