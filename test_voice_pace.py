import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch
from voice import synthesize
class VoicePaceTests(unittest.TestCase):
    def test_pace(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            model=p/"voice.onnx"
            model.touch()
            (p/"voice.onnx.json").touch()
            def run(args,**kw):
                with wave.open(args[args.index("--output_file")+1],"wb") as w:
                    w.setparams((1,2,16000,0,"NONE","not compressed"))
                    w.writeframes(b"\x01\x00"*160)
            with patch("voice.shutil.which",return_value="piper"),patch("voice.subprocess.run",side_effect=run) as m:
                synthesize("Merhaba",model,p/"out.wav",pace=0.8)
                self.assertIn("--length_scale",m.call_args.args[0])
                with self.assertRaises(ValueError): synthesize("Merhaba",model,p/"bad.wav",pace=0)
