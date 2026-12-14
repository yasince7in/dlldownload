import tempfile
import unittest
import wave
from pathlib import Path
from effect_synth import synthesize,KINDS
class SynthTests(unittest.TestCase):
    def test_assets(self):
        with tempfile.TemporaryDirectory() as d:
            for kind in KINDS:
                p=Path(d)/(kind+".wav")
                synthesize(kind,p,0.2)
                with wave.open(str(p)) as w:
                    self.assertEqual(w.getnframes(),4800)
                    self.assertEqual(w.getframerate(),24000)
                    self.assertTrue(any(w.readframes(4800)))
                with self.assertRaises(FileExistsError): synthesize(kind,p,0.2)
            q=Path(d)/"copy.wav"
            synthesize("rain",q,0.2)
            self.assertEqual(q.read_bytes(),(Path(d)/"rain.wav").read_bytes())
