import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from finish import finish

class FinishTests(unittest.TestCase):
    def test_empty_manifest(self):
        with self.assertRaises(ValueError):
            finish([], "voice.onnx", "final.mp4")

    @patch("finish.shutil.which", return_value="ffmpeg")
    @patch("finish.subprocess.run")
    @patch("finish.mux")
    @patch("finish.synthesize")
    @patch("finish.assemble")
    def test_pipeline(self, assemble, synthesize, mux, run, which):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            clip = root / "input.mp4"
            clip.touch()
            assemble.side_effect = lambda clips, output: output
            synthesize.side_effect = lambda text, model, output: output
            mux.side_effect = lambda video, audio, output: output
            run.side_effect = lambda args, **kwargs: Path(args[-1]).write_bytes(b"video")
            target = root / "final.mp4"
            self.assertEqual(finish([{"clip": str(clip), "dialogue": "Merhaba"}], "voice.onnx", target), target)
            assemble.assert_called_once()
            synthesize.assert_called_once()
            mux.assert_called_once()
            run.assert_called_once()
            self.assertEqual(target.read_bytes(), b"video")

    def test_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "final.mp4"
            target.write_bytes(b"keep")
            with self.assertRaises(ValueError):
                finish([{}], "voice.onnx", target)
            self.assertEqual(target.read_bytes(), b"keep")
