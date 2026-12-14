import unittest
from animation_locomotion import plan
from animation_gait import gait_cycles

class GaitTests(unittest.TestCase):
    def test_distance(self):
        motion=plan("Actor",[(0,0,0),(0,4,0)],2,24)
        gait=gait_cycles(motion,1,0.5)[0]
        self.assertAlmostEqual(gait["cycles"],4)
        self.assertAlmostEqual(gait["playback_rate"],1)
    def test_turn_gap(self):
        motion=plan("Actor",[(0,0,0),(0,2,0),(2,2,0)],2,24)
        gait=gait_cycles(motion,1,0.5)
        self.assertAlmostEqual(gait[1]["start"],1.5)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            gait_cycles({"segments":[]},0,1)
