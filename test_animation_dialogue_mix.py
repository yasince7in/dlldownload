import tempfile
import unittest
import wave
from pathlib import Path
from animation_dialogue_audio import prepare_dialogue
from animation_dialogue_mix import render_dialogue
class MixTests(unittest.TestCase):
    def test_pause(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.wav"
            with wave.open(str(p),"wb") as w:
                w.setparams((1,2,16000,0,"NONE","not compressed"))
                w.writeframes(b"\x01\x00"*16000)
            plan=prepare_dialogue(["A","B"],[{"speaker":s,"dialogue":"Selam","audio":str(p)} for s in ("A","B")])
            out=render_dialogue(plan,Path(d)/"out.wav")
            with wave.open(str(out),"rb") as w:
                self.assertEqual(w.getnframes(),36800)
                w.setpos(16000)
                self.assertEqual(w.readframes(4800),bytes(9600))
