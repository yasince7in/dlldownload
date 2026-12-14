import tempfile
import unittest
from pathlib import Path
from nova_character_identity import register,scene_inputs

class IdentityTest(unittest.TestCase):
    def test_continuity(self):
        with tempfile.TemporaryDirectory() as folder:
            ref=Path(folder)/"ref.png"
            ref.write_bytes(b"reference fixture")
            frame=Path(folder)/"last.png"
            frame.write_bytes(b"frame fixture")
            identity=register("Riza","Black hair","Blue shirt",ref,"voice-1")
            scene=scene_inputs(identity,"Walks into room",frame)
            self.assertEqual(scene["initial_frame"],str(frame))
            self.assertEqual(scene["voice_id"],"voice-1")
            self.assertIn("Blue shirt",scene["prompt"])
            ref.write_bytes(b"changed")
            with self.assertRaises(ValueError): scene_inputs(identity,"Walks")
if __name__=="__main__": unittest.main()
