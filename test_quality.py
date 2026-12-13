import unittest
from quality import assess

class QualityTests(unittest.TestCase):
    def test_valid(self):
        data = {"streams": [{"codec_type":"video","width":1280,"height":720,"avg_frame_rate":"30/1"},{"codec_type":"audio"}],"format":{"duration":"5"}}
        result = assess(data, decoded=True)
        self.assertTrue(result["technical_pass"])
        self.assertFalse(result["release_ready"])
        self.assertFalse(result["lip_sync_verified"])
    def test_invalid(self):
        result = assess({}, decoded=False)
        self.assertFalse(result["technical_pass"])
        self.assertIn("missing_audio", result["issues"])
        self.assertIn("decode_failed", result["issues"])
