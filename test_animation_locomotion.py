import unittest
from animation_locomotion import plan

class LocomotionTests(unittest.TestCase):
    def test_straight(self):
        p=plan("Actor",[(0,0,0),(0,4,0)],2,24)
        self.assertEqual(p["duration"],2)
        self.assertEqual(p["track"]["keys"][-1]["position"],[0,4,0])
        self.assertEqual(p["segments"][0]["speed"],2)

    def test_turn(self):
        p=plan("Actor",[(0,0,0),(0,2,0),(2,2,0)],2,24)
        self.assertAlmostEqual(p["duration"],2.5)
        keys=p["track"]["keys"]
        self.assertEqual(keys[1]["position"],keys[2]["position"])
        self.assertGreater(keys[2]["time"],keys[1]["time"])

    def test_invalid(self):
        for points in ([(0,0,0),(0,0,0)],[(0,0,0),(1,0,1)],[(0,0,0),(float("nan"),0,0)]):
            with self.assertRaises(ValueError):
                plan("Actor",points)
        with self.assertRaises(ValueError):
            plan("Actor",[(0,0,0),(1,0,0)],0)

if __name__=="__main__":
    unittest.main()
