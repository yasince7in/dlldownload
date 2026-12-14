import unittest,tempfile
from nova_autopilot import run
from nova_smart_correction import correction
class CorrectionTest(unittest.TestCase):
    def test_retry(self):
        plan={"scenes":[{"shot_index":0}]}
        calls=[]
        def generate(scene,work,previous,feedback):
            calls.append((dict(scene),feedback))
            p=work/"clip.mp4";p.write_bytes(b"test");return p
        def review(*args):
            return {"accepted":len(calls)>1,"feedback":"fix","checks":{"identity":"fail" if len(calls)==1 else "pass"}}
        def assemble(clips,path):
            path.write_bytes(b"film");return path
        with tempfile.TemporaryDirectory() as tmp:run(plan,tmp,generate,review,assemble)
        self.assertTrue(calls[1][0]["original_reference"])
        self.assertEqual(calls[1][0]["shot_index"],0)
        self.assertNotIn("original_reference",plan["scenes"][0])
    def test_environment(self):
        self.assertFalse(correction({"checks":{"environment":"fail"}})["original_reference"])
