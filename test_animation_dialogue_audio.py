import tempfile
import unittest
import wave
from pathlib import Path
from animation_dialogue_audio import prepare_dialogue
class AudioDialogueTests(unittest.TestCase):
    def test_measured_duration(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"speech.wav"
            with wave.open(str(p),"wb") as w:
                w.setparams((1,2,16000,0,"NONE","not compressed"))
                w.writeframes(bytes(32000))
            turns=[{"speaker":s,"dialogue":"Merhaba","audio":str(p),"duration":99} for s in ("A","B")]
            plan=prepare_dialogue(["A","B"],turns)
            self.assertEqual(plan["duration"],2.3)
            self.assertEqual(plan["turns"][1]["start"],1.3)
