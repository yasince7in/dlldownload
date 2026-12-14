"""Build a dialogue timeline from actual PCM WAV clips."""
import wave
from pathlib import Path
from animation_interaction import compile_dialogue

def prepare_dialogue(cast,turns):
    measured=[]
    for turn in turns:
        path=Path(turn["audio"]).resolve(strict=True)
        with wave.open(str(path),"rb") as wav:
            duration=wav.getnframes()/wav.getframerate()
        measured.append(dict(turn,duration=duration,audio=str(path)))
    plan=compile_dialogue(cast,measured)
    for cue,turn in zip(plan["turns"],measured):
        cue["audio"]=turn["audio"]
    return plan
