"""Structured dialogue synthesis and sequential audio timing."""
import math
from pathlib import Path
from animation_voice import synthesize,voice_key
from animation_audio import mux
import wave

def build_dialogue(lines,profiles,folder,piper="piper",synth=synthesize):
    if not 1<=len(lines)<=200:
        raise ValueError("Invalid dialogue length")
    folder=Path(folder).resolve()
    folder.mkdir(parents=True,exist_ok=True)
    for line in lines:
        if line["character"] not in profiles or not isinstance(line["text"],str) or not line["text"].strip() or len(line["text"])>5000:
            raise ValueError("Invalid dialogue line")
        gap=line.get("pause",0.3)
        if not isinstance(gap,(int,float)) or not math.isfinite(gap) or not 0<=gap<=10:
            raise ValueError("Invalid pause")
    cursor=0.0
    cues=[]
    for line in lines:
        profile=profiles[line["character"]]
        path=folder/(voice_key(line["text"],profile)+".wav")
        if not path.exists():
            synth(line["text"],profile,path,piper=piper)
        with wave.open(str(path),"rb") as audio:
            duration=audio.getnframes()/audio.getframerate()
        if not 0<duration<=600 or cursor+duration>600:
            raise ValueError("Dialogue exceeds duration limit")
        cues.append({"character":line["character"],"text":line["text"],"file":str(path),"start":cursor,"end":cursor+duration,"gain":1})
        cursor+=duration+line.get("pause",0.3)
    return {"cues":cues,"duration":cues[-1]["end"]}

def render_dialogue(video,output,timeline,video_duration,ffmpeg="ffmpeg"):
    if timeline["duration"]>video_duration:
        raise ValueError("Dialogue exceeds video duration")
    return mux(video,output,timeline["cues"],video_duration,ffmpeg)
