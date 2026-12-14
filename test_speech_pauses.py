import tempfile
import unittest
import wave
from pathlib import Path
from speech_pauses import join_segments
class PauseTests(unittest.TestCase):
    def test_join(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); src=p/"a.wav"; out=p/"out.wav"
            with wave.open(str(src),"wb") as w:
                w.setparams((1,2,16000,0,"NONE","not compressed"))
                w.writeframes(b"\x01\x00"*1600)
            join_segments([(src,0.25),(src,0)],out)
            with wave.open(str(out),"rb") as w:
                self.assertEqual(w.getnframes(),7200)
                self.assertEqual(w.readframes(7200)[3200:11200],b"\x00"*8000)
            with self.assertRaises(FileExistsError): join_segments([(src,0)],out)
