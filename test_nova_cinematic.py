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
    def test_environment(self):
        from nova_cinematic import lock_environment
        plan={"scenes":[{"scene_group":0,"visual":"kitchen","lighting":"warm"},{"scene_group":0,"visual":"close-up","lighting":"cold"},{"scene_group":1,"visual":"street","lighting":"day"}]}
        shots=lock_environment(plan)["scenes"]
        self.assertEqual([s["environment_anchor"] for s in shots],["kitchen","kitchen","street"])
        self.assertEqual([s["lighting"] for s in shots],["warm","warm","day"])
    def test_group_reset(self):
        shots=plan_dialogue({"scenes":[{"scene_group":0,"speaker":"A","camera":"close"},{"scene_group":0,"speaker":"B","camera":"close"},{"scene_group":1,"speaker":"B","camera":"close"}]})["scenes"]
        self.assertEqual(shots[-1]["camera_axis"],"screen right")
