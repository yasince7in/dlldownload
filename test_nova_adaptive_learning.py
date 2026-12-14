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
