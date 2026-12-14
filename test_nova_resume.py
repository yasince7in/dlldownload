import tempfile,unittest
from pathlib import Path
from nova_autopilot import run
class ResumeTest(unittest.TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls=[]
            plan={"scenes":[{"id":1},{"id":2}]}
            def generate(scene,work,previous,feedback):
                calls.append(scene["id"])
                if scene["id"]==2 and calls.count(2)==1:raise RuntimeError("Interrupted")
                p=work/"clip.mp4";p.write_bytes(b"test");return p
            def review(*args):return {"accepted":True,"feedback":""}
            def assemble(clips,out):
                out.write_bytes(b"film");return out
            with self.assertRaises(RuntimeError):run(plan,tmp,generate,review,assemble)
            with self.assertRaises(ValueError):run({"scenes":[{}]},tmp,generate,review,assemble,resume=True)
            run(plan,tmp,generate,review,assemble,resume=True)
            self.assertEqual(calls,[1,2,2])
