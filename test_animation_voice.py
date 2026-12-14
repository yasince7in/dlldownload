import tempfile
import unittest
from pathlib import Path
from animation_voice import voice_key,synthesize,digest

class VoiceTests(unittest.TestCase):
    def test_identity(self):
        p={"model_sha256":"a","config_sha256":"b"}
        self.assertEqual(voice_key("Merhaba",p),voice_key("Merhaba",dict(p,speaker=0,length_scale=1.0)))
        self.assertNotEqual(voice_key("Merhaba",p),voice_key("Merhaba",dict(p,speaker=1)))
        self.assertNotEqual(voice_key("Merhaba",p),voice_key("Günaydın",p))
    def test_checksum(self):
        with tempfile.TemporaryDirectory() as d:
            model=Path(d)/"model.onnx"
            config=Path(d)/"model.json"
            model.write_bytes(b"test")
            config.write_text("{}")
            p={"model":model,"config":config,"model_sha256":"wrong","config_sha256":digest(config)}
            with self.assertRaisesRegex(ValueError,"checksum"):
                synthesize("Merhaba",p,Path(d)/"voice.wav")
