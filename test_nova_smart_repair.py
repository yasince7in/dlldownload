import unittest,tempfile,json
from pathlib import Path
from nova_autopilot import run
class RepairTest(unittest.TestCase):
    def test_repair(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls=[]
            def generate(scene,work,previous,feedback):
                calls.append("generate");p=work/"clip.mp4";p.write_bytes(b"original");return p
            def review(scene,clip,previous):
                return {"accepted":clip.read_bytes()==b"fixed","feedback":"audio","failure_kind":"audio"}
            def repair(scene,work,clip,verdict):
                calls.append("repair");p=work/"fixed.mp4";p.write_bytes(b"fixed");return p
            def assemble(clips,output):
                output.write_bytes(clips[0].read_bytes());return output
            run({"scenes":[{}]},tmp,generate,review,assemble,repair=repair)
            self.assertEqual(calls,["generate","repair"])
            self.assertTrue(json.loads((Path(tmp)/"progress.json").read_text())["scenes"][0]["attempts"][1]["repair"])
