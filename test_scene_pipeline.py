import unittest
from unittest.mock import patch
from pathlib import Path
from scene_pipeline import produce_scene

class PipelineTests(unittest.TestCase):
    @patch("scene_pipeline.evaluate_semantics")
    @patch("scene_pipeline.synchronize")
    @patch("scene_pipeline.synthesize")
    @patch("scene_pipeline.repair_scene")
    def test_wiring(self, repair, speech, sync, semantics):
        speech.side_effect = lambda text, model, path: path
        semantics.return_value = {"identity_verified": True}
        calls = []
        def retry(render, output, check, attempts):
            candidate = Path("candidate.mp4")
            render(1, candidate)
            return check(candidate)
        repair.side_effect = retry
        result = produce_scene(lambda n,p: calls.append((n,p)), "Merhaba", "voice.onnx", "ref.png", "lip", "quality", {}, "out.mp4")
        self.assertTrue(result["identity_verified"])
        self.assertEqual(calls[0][0], 1)
        sync.assert_called_once()
        semantics.assert_called_once()
