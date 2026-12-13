import tempfile
import unittest
from pathlib import Path
from continuity import validate_continuity

class ContinuityTests(unittest.TestCase):
    def test_contract(self):
        with tempfile.TemporaryDirectory() as d:
            ref = Path(d) / "ref.png"
            voice = Path(d) / "voice.onnx"
            ref.write_bytes(b"reference")
            voice.write_bytes(b"voice")
            c = dict(character_id="riza", appearance="same face", wardrobe="white shirt", voice_model=str(voice), references=[str(ref)])
            s = dict(c, dialogue="Merhaba")
            result = validate_continuity(c, [s])
            self.assertEqual(result["scene_count"], 1)
            self.assertFalse(result["visual_identity_verified"])
            with self.assertRaises(ValueError):
                validate_continuity(c, [dict(s, wardrobe="red shirt")])
