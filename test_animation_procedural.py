import unittest
from animation_procedural import envelope

class ProceduralTests(unittest.TestCase):
    def test_neutral_endpoints(self):
        for kind in ("nod","shrug","wave"):
            self.assertAlmostEqual(envelope(kind,0),0)
            self.assertAlmostEqual(envelope(kind,1),0)
    def test_shrug_peak(self):
        self.assertAlmostEqual(envelope("shrug",0.5),1)
    def test_unknown(self):
        with self.assertRaises(ValueError):
            envelope("unknown",0)
