import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch
from voice_adapter import synthesize_expressive
class AdapterTests(unittest.TestCase):
    def test_adapter(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); engine=p/"engine"; ref=p/"ref.wav"; engine.touch(); ref.touch()
            def run(args,**kwargs):
                with wave.open(args[-1],"wb") as w:
                    w.setparams((1,2,16000,0,"NONE","not compressed"))
                    w.writeframes(b"\x00\x00"*160)
            with patch("voice_adapter.subprocess.run",side_effect=run) as m:
                synthesize_expressive("Merhaba",ref,engine,p/"out.wav","sad",0.8)
                self.assertIn("sad",m.call_args.args[0])
                self.assertEqual(m.call_args.kwargs["input"],b"Merhaba")
            with self.assertRaises(ValueError):
                synthesize_expressive("Merhaba",ref,engine,p/"bad.wav","unknown")
