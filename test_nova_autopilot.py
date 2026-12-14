import unittest,tempfile,json
from pathlib import Path
from nova_autopilot import run

class AutopilotTest(unittest.TestCase):
    def test_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls=[]
            def generate(scene,work,previous,feedback):
                calls.append((previous,feedback))
                p=work/"clip.mp4";p.write_bytes(b"test");return p
            def review(scene,clip,previous):
                return {"accepted":len(calls)>1,"feedback":"Fix appearance"}
            def assemble(clips,target):
                self.assertEqual(len(clips),2)
                target.write_bytes(b"test");return target
            run({"scenes":[{},{}]},tmp,generate,review,assemble)
            self.assertEqual(calls[1][1],"Fix appearance")
            self.assertIsNotNone(calls[2][0])
            self.assertEqual(json.loads((Path(tmp)/"progress.json").read_text())["status"],"completed")
    def test_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            def generate(scene,work,previous,feedback):
                p=work/"clip.mp4";p.write_bytes(b"test");return p
            with self.assertRaises(RuntimeError):
                run({"scenes":[{}]},tmp,generate,lambda *a:{"accepted":False,"feedback":"bad"},lambda *a:self.fail("must not assemble"),max_attempts=2)
            state=json.loads((Path(tmp)/"progress.json").read_text())
            self.assertEqual(state["status"],"failed")
            self.assertEqual(len(state["scenes"][0]["attempts"]),2)
