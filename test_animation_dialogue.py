import tempfile
import unittest
import wave
from animation_dialogue import build_dialogue

class DialogueTests(unittest.TestCase):
    def test_timing_and_reuse(self):
        calls=[]
        def fake(text,profile,path,piper):
            calls.append(text)
            with wave.open(str(path),"wb") as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(8000)
                f.writeframes(bytes(16000))
        profiles={"Riza":{"model_sha256":"a","config_sha256":"b"}}
        lines=[{"character":"Riza","text":"Merhaba","pause":0.5},{"character":"Riza","text":"Merhaba"}]
        with tempfile.TemporaryDirectory() as folder:
            result=build_dialogue(lines,profiles,folder,synth=fake)
            self.assertEqual(calls,["Merhaba"])
            self.assertEqual(result["cues"][1]["start"],1.5)
            self.assertEqual(result["duration"],2.5)
            with self.assertRaises(ValueError):
                build_dialogue([{"character":"Unknown","text":"Merhaba"}],profiles,folder,synth=fake)
