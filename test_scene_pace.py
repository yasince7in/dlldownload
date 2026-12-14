import unittest
from unittest.mock import patch
from scene_pipeline import produce_scene
class ScenePaceTests(unittest.TestCase):
    def test_pace(self):
        with patch("scene_pipeline.synthesize",return_value="audio.wav") as synth:
            result=produce_scene(None,"Merhaba","voice","ref","lip","quality",{},"out",speech_check=lambda a,t:{"dialogue_pass":False},pace=0.8)
            self.assertFalse(result["accepted"])
            self.assertEqual(synth.call_args.kwargs["pace"],0.8)
