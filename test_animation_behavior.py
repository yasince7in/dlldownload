import unittest
from animation_behavior import idle_tracks
class BehaviorTests(unittest.TestCase):
    def test_idle(self):
        args=("Actor","Blink","Breath",12)
        tracks=idle_tracks(*args)
        self.assertEqual(tracks,idle_tracks(*args))
        self.assertNotEqual(tracks,idle_tracks(*args,seed=7))
        self.assertIn(1,[k["value"] for k in tracks[0]["keys"]])
        for track in tracks:
            times=[k["time"] for k in track["keys"]]
            self.assertEqual(times,sorted(set(times)))
            self.assertEqual(times[-1],12)
            self.assertTrue(all(0<=k["value"]<=1 for k in track["keys"]))
