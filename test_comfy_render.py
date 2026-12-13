import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from comfy_render import render

class RenderTests(unittest.TestCase):
    @patch("comfy_render.status")
    @patch("comfy_render.submit")
    def test_output(self, submit, status):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "clip.mp4").write_bytes(b"clip")
            submit.return_value = {"prompt_id":"test"}
            status.return_value = {"completed":True,"state":"success","outputs":{"9":{"gifs":[{"filename":"clip.mp4","type":"output"}]}}}
            target = root / "final.mp4"
            self.assertEqual(render({}, "1", "prompt", target, root, "9"), target)
            self.assertEqual(target.read_bytes(), b"clip")
            with self.assertRaises(ValueError):
                render({}, "1", "prompt", target, root, "9")
