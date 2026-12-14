import unittest
from animation_emotion import emotion_tracks,CHANNELS
class EmotionTests(unittest.TestCase):
    def test_transition(self):
        shapes={c:c for c in CHANNELS}
        cues=[{"time":0,"emotion":"happy","transition":1}]
        smile=emotion_tracks("Actor",shapes,cues)[0]["keys"]
        self.assertAlmostEqual(smile[15]["value"],.4)
        self.assertAlmostEqual(smile[-1]["value"],.8)
        with self.assertRaises(ValueError):
            emotion_tracks("Actor",shapes,cues+[{"time":.5,"emotion":"sad"}])
