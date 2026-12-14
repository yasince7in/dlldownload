import unittest
from nova_cinematic import plan_dialogue
class CinematicTest(unittest.TestCase):
    def test_axis(self):
        plan={"scenes":[{"speaker":s,"camera":"close-up"} for s in ("A","B","A",None,"B","A")]}
        result=plan_dialogue(plan)["scenes"]
        self.assertEqual([s.get("camera_axis") for s in result],["screen right","screen left","screen right",None,"screen right","screen left"])
        self.assertEqual(plan["scenes"][0]["camera"],"close-up")
    def test_three(self):
        plan={"scenes":[{"speaker":s,"camera":"close-up"} for s in ("A","B","C")]}
        self.assertEqual(plan_dialogue(plan)["scenes"][-1]["camera_axis"],"unconstrained")
