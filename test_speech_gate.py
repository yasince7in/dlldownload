import unittest
from unittest.mock import patch, Mock
from scene_pipeline import produce_scene

class SpeechGateTests(unittest.TestCase):
    @patch("scene_pipeline.synthesize")
    @patch("scene_pipeline.repair_scene")
    def test_rejection(self, repair, synthesize):
        synthesize.return_value = "speech.wav"
        render = Mock()
        result = produce_scene(render, "Merhaba", "voice", "ref", "lip", "quality", {}, "out.mp4", speech_check=lambda a,b: {"dialogue_pass":False})
        self.assertFalse(result["accepted"])
        render.assert_not_called()
        repair.assert_not_called()
