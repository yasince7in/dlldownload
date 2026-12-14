import unittest
from animation_gesture import plan_gestures

class GestureTests(unittest.TestCase):
    def test_repeatable(self):
        cues=[{"start":0,"end":3,"emotion":"angry"}]
        actions={"angry":["Point","Fist"]}
        a=plan_gestures("Actor",cues,actions)
        self.assertEqual(a,plan_gestures("Actor",cues,actions))
        self.assertIn(a["clips"][0]["action"],actions["angry"])
        self.assertLessEqual(a["clips"][0]["start"]+a["clips"][0]["duration"],3)
    def test_short(self):
        self.assertEqual(plan_gestures("Actor",[{"start":0,"end":0.3}],{"neutral":["Wave"]})["clips"],[])
    def test_overlap(self):
        with self.assertRaises(ValueError):
            plan_gestures("Actor",[{"start":0,"end":2},{"start":1,"end":3}],{})
