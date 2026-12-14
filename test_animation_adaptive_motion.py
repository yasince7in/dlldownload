import unittest
from animation_adaptive_motion import adapt_track

class AdaptiveTests(unittest.TestCase):
    def setUp(self):
        self.track={"object":"Actor","keys":[{"time":0,"position":[0,0,0]},{"time":1,"position":[1,0,0]}]}
    def test_slope(self):
        result=adapt_track(self.track,lambda x,y:{"position":[x,y,x*0.2],"slope":12},clearance=1)
        self.assertAlmostEqual(result["keys"][-1]["position"][2],1.2)
        self.assertEqual(len(result["keys"]),11)
        self.assertEqual(self.track["keys"][-1]["position"][2],0)
    def test_missing(self):
        with self.assertRaises(ValueError):
            adapt_track(self.track,lambda x,y:None)
    def test_steep(self):
        with self.assertRaises(ValueError):
            adapt_track(self.track,lambda x,y:{"position":[x,y,0],"slope":60})
    def test_step(self):
        with self.assertRaises(ValueError):
            adapt_track(self.track,lambda x,y:{"position":[x,y,int(x>0.5)],"slope":0})
