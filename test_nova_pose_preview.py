import unittest
from nova_pose_preview import visible_pose,report

def frame():
    return {"pose":[[[.4,.5,0]]*33],"pose_visibility":[[.9]*33],
            "pose_presence":[[.9]*33],"hands":[]}

class PoseTests(unittest.TestCase):
    def test_full_body(self):
        f=frame()
        data={"frames":[f],"summary":{"fps":30}}
        r=report(data)
        self.assertEqual(r["coverage_percent"]["full_body"],100.)
        self.assertTrue(r["full_body_candidate"])
    def test_hidden_ankle(self):
        f=frame()
        f["pose_visibility"][0][27]=.1
        r=report({"frames":[f],"summary":{"fps":30}})
        self.assertEqual(r["coverage_percent"]["legs"],0.)
        self.assertFalse(r["full_body_candidate"])
    def test_out_of_frame(self):
        f=frame()
        f["pose"][0][15]=[1.2,.5,0]
        self.assertNotIn(15,visible_pose(f))
    def test_low_fps(self):
        self.assertFalse(report({"frames":[frame()],"summary":{"fps":10}})["full_body_candidate"])
    def test_old_data(self):
        with self.assertRaises(ValueError):
            report({"frames":[{"pose":[]}],"summary":{"fps":30}})

if __name__=="__main__":
    unittest.main()
