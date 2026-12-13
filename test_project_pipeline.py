import tempfile
import unittest
from pathlib import Path
from project_pipeline import run_project

class ProjectTests(unittest.TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            asset = root / "asset"
            asset.write_bytes(b"asset")
            (root / "asset.json").write_text("{}")
            config = {k:str(asset) for k in ("voice_model","reference","render_engine","lip_engine","quality_engine")}
            config.update(scenes=[dict(prompt="a",dialogue="a"),dict(prompt="b",dialogue="b")], thresholds={})
            calls = []
            def produce(render, dialogue, voice, ref, lip, quality, thresholds, target):
                calls.append(dialogue)
                if dialogue == "b" and calls.count("b") == 1:
                    return {"accepted":False}
                target.write_bytes(dialogue.encode())
                return {"accepted":True}
            def assemble(clips, target):
                target.write_bytes(b"".join(p.read_bytes() for p in clips))
            workspace = root / "work"
            self.assertFalse(run_project(config, workspace, produce, assemble)["completed"])
            self.assertTrue(run_project(config, workspace, produce, assemble)["completed"])
            self.assertEqual(calls, ["a","b","b"])
            self.assertEqual((workspace / "movie.mp4").read_bytes(), b"ab")
            config["scenes"][0]["prompt"] = "changed"
            with self.assertRaises(ValueError):
                run_project(config, workspace, produce, assemble)
