import tempfile,unittest
from pathlib import Path
from nova_adaptive_learning import Learning
class LearningTest(unittest.TestCase):
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"memory.db"
            m=Learning(p)
            for _ in range(3):
                m.record("wan","model","cinematic","identity","original",True)
                m.record("wan","model","cinematic","identity","previous",False)
            m=Learning(p)
            self.assertEqual(m.choose("wan","model","cinematic","identity",["previous","original"]),"original")
            self.assertEqual(m.choose("wan","other","cinematic","identity",["previous","original"]),"previous")

    def test_autopilot_selection(self):
        from nova_autopilot import run
        with tempfile.TemporaryDirectory() as tmp:
            m=Learning(Path(tmp)/"memory.db")
            m.record("wan","model","cinematic","identity","original",False)
            m.record("wan","model","cinematic","identity","continuity",True)
            calls=[]
            def generate(scene,work,previous,feedback):
                calls.append(dict(scene))
                p=work/"clip.mp4";p.write_bytes(b"clip");return p
            def review(*args):
                return {"accepted":len(calls)>1,"feedback":"fix","checks":{"identity":"fail" if len(calls)==1 else "pass"}}
            def assemble(clips,path):
                path.write_bytes(b"film");return path
            run({"scenes":[{}]},Path(tmp)/"film",generate,review,assemble,learning=m,review_model="model")
            self.assertFalse(calls[1]["original_reference"])
            import json,sqlite3
            state=json.loads((Path(tmp)/"film"/"progress.json").read_text())
            self.assertEqual(state["scenes"][0]["attempts"][1]["strategy"],"continuity")
            with sqlite3.connect(m.path) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM strategy_outcomes WHERE strategy='continuity' AND accepted=1").fetchone()[0],2)
