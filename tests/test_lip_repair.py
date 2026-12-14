import unittest
from nova_lip_repair import prefer_candidate

def verdict(a,b,accepted=True,n=20):
    return {"accepted":accepted,"av_alignment":{"status":"measured","speech_motion_fraction":a,"silence_motion_fraction":b,"speech_samples":n,"silence_samples":n}}

class LipRepairTests(unittest.TestCase):
    def test_improvement(self):
        self.assertTrue(prefer_candidate(verdict(.4,.3),verdict(.8,.2)))
    def test_rejected_candidate(self):
        self.assertFalse(prefer_candidate(verdict(.4,.3),verdict(.8,.2,False)))
    def test_insufficient_evidence(self):
        self.assertFalse(prefer_candidate(verdict(.4,.3),verdict(.8,.2,n=3)))
    def test_regression(self):
        self.assertFalse(prefer_candidate(verdict(.8,.2),verdict(.4,.3)))
    def test_unknown(self):
        self.assertFalse(prefer_candidate(verdict(.4,.3),{"accepted":True}))
