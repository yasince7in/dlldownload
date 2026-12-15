import unittest
from nova_autonomous_film import repair_voice_profiles

class VoiceRepairTest(unittest.TestCase):
    def test_identity_and_pacing(self):
        original={"actor":{"model_sha256":"a","config_sha256":"b","speaker":3,"length_scale":1.0}}
        for i in range(3):
            candidate=repair_voice_profiles(original,i)["actor"]
            for key in ("model_sha256","config_sha256","speaker"):
                self.assertEqual(candidate[key],original["actor"][key])
            self.assertNotEqual(candidate["length_scale"],1.0)
        self.assertEqual(original["actor"]["length_scale"],1.0)

    def test_bounds(self):
        self.assertEqual(repair_voice_profiles({"a":{"length_scale":2}},0)["a"]["length_scale"],2)
        self.assertEqual(repair_voice_profiles({"a":{"length_scale":0.5}},1)["a"]["length_scale"],0.5)
