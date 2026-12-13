import tempfile
import unittest
from pathlib import Path
from repair import repair_scene

class RepairTests(unittest.TestCase):
    def test_retry(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "final.mp4"
            def render(n, p):
                p.write_bytes(str(n).encode())
            def technical(p):
                return {"technical_pass": p.read_bytes() == b"2"}
            def semantic(p):
                return dict(identity_verified=True, lip_sync_verified=True, voice_verified=True)
            result = repair_scene(render, target, semantic, technical_check=technical)
            self.assertTrue(result["accepted"])
            self.assertEqual(target.read_bytes(), b"2")
    def test_no_semantic_checker(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "final.mp4"
            result = repair_scene(lambda n,p:p.write_bytes(b"x"), target, attempts=2, technical_check=lambda p:{"technical_pass":True})
            self.assertFalse(result["accepted"])
            self.assertEqual(len(result["attempts"]), 2)
            self.assertFalse(target.exists())
