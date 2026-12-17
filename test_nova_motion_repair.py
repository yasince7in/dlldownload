import copy
import unittest
from nova_motion_repair import repair

def frame(x=.4, confidence=.9):
    return {"pose":[[[x,.5,0] for _ in range(33)]],
            "pose_visibility":[[confidence]*33],
            "pose_presence":[[confidence]*33], "hands":[]}

def data(frames):
    return {"summary":{"fps":20},"frames":frames}

class RepairTest(unittest.TestCase):
    def test_short_gap(self):
        a,b,c=frame(.4),frame(.5,.1),frame(.6)
        src=data([a,b,c]); before=copy.deepcopy(src)
        fixed=repair(src)
        self.assertEqual(src,before)
        self.assertAlmostEqual(fixed["frames"][1]["pose"][0][0][0],.5)
        self.assertEqual(len(fixed["frames"][1]["inferred_pose_joints"]),33)
        self.assertEqual(fixed["motion_repair"]["inferred_joint_samples"],33)
    def test_long_gap(self):
        fixed=repair(data([frame()]+[frame(confidence=.1) for _ in range(6)]+[frame()]))
        self.assertEqual(fixed["motion_repair"]["inferred_joint_samples"],0)
    def test_no_extrapolation(self):
        fixed=repair(data([frame(confidence=.1),frame(),frame(confidence=.1)]))
        self.assertEqual(fixed["motion_repair"]["inferred_joint_samples"],0)
    def test_offscreen(self):
        fixed=repair(data([frame(),frame(1.1,.1),frame()]))
        self.assertEqual(fixed["motion_repair"]["inferred_joint_samples"],0)
    def test_large_jump(self):
        fixed=repair(data([frame(.1),frame(.5,.1),frame(.9)]))
        self.assertEqual(fixed["motion_repair"]["inferred_joint_samples"],0)
    def test_no_pose(self):
        missing={"pose":[],"pose_visibility":[],"hands":[]}
        fixed=repair(data([frame(),missing,frame()]))
        self.assertEqual(fixed["motion_repair"]["inferred_joint_samples"],0)

if __name__=="__main__":
    unittest.main()
