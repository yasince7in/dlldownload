import json
import tempfile
import unittest
import wave
from pathlib import Path
from types import SimpleNamespace
from animation_alignment import align
class AlignmentTests(unittest.TestCase):
    def test_bounds(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            audio=root/"speech.wav"
            engine=root/"engine"
            engine.touch()
            with wave.open(str(audio),"wb") as w:
                w.setparams((1,2,16000,0,"NONE","not compressed"))
                w.writeframes(bytes(32000))
            items=[{"start":0,"end":0.5,"phoneme":"a"}]
            def runner(*args,**kwargs): return SimpleNamespace(stdout=json.dumps(items))
            self.assertEqual(align(audio,"a",engine,runner),items)
            items[0]["end"]=2
            with self.assertRaises(ValueError): align(audio,"a",engine,runner)
