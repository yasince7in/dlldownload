import unittest
from model_profile import recommend
class ProfileTests(unittest.TestCase):
    def test_profiles(self):
        g=1024**3
        h={"ram_bytes":32*g,"gpus":[{"free_mib":24000}]}
        self.assertEqual(recommend(h,100*g)["profile"],"high")
        self.assertEqual(recommend(h,50*g)["profile"],"balanced")
        self.assertEqual(recommend(h,30*g)["profile"],"low")
        self.assertEqual(recommend(h,1*g)["profile"],"planning")
        self.assertEqual(recommend(dict(h,ram_bytes=None),100*g)["profile"],"planning")
