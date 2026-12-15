import unittest
from nova_lip_repair import prefer_candidate

class LipSpeechGuardTest(unittest.TestCase):
    def verdict(self,motion,wer):
        return {"accepted":True,"speech":{"accepted":True,"word_error_rate":wer},"av_alignment":{"status":"measured","speech_motion_fraction":motion,"silence_motion_fraction":0.1,"speech_samples":20,"silence_samples":20}}

    def test_speech_preservation(self):
        original=self.verdict(.3,.05)
        self.assertFalse(prefer_candidate(original,self.verdict(.8,.1)))
        self.assertTrue(prefer_candidate(original,self.verdict(.8,.05)))
        candidate=self.verdict(.8,0)
        del candidate["speech"]
        self.assertFalse(prefer_candidate(original,candidate))
