import unittest
from animation_timeline import compile_track
class TimelineTests(unittest.TestCase):
    def test_motion(self):
        frames=compile_track([{"time":0,"position":[0,0,0]},{"time":1,"position":[2,0,0]}],30)
        self.assertEqual(len(frames),31)
        self.assertEqual(frames[15]["position"],[1,0,0])
        self.assertEqual(frames[-1]["position"],[2,0,0])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            compile_track([{"time":0,"position":[float("nan"),0,0]}])
