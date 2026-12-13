import unittest
from unittest.mock import patch
from scene_pipeline import produce_scene

class CombinedGateTests(unittest.TestCase):
    @patch("scene_pipeline.repair_scene")
    @patch("scene_pipeline.evaluate_semantics")
    @patch("scene_pipeline.synthesize")
    def test_face_rejects(self, speech, semantic, repair):
        speech.return_value = "audio.wav"
        semantic.return_value = dict(identity_verified=True,voice_verified=True,lip_sync_verified=True)
        repair.side_effect = lambda render, output, check, attempts: check("candidate.mp4")
        result = produce_scene(None,"hello","voice","ref","lip","quality",{},"out.mp4",face_check=lambda *a:{"identity_verified":False},voice_check=lambda *a:{"voice_verified":False})
        self.assertFalse(result["identity_verified"])
        self.assertFalse(result["voice_verified"])
