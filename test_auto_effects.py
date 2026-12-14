import tempfile
import unittest
from pathlib import Path
from effect_director import plan
class AutoEffectsTests(unittest.TestCase):
    def test_generate(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"effects"
            scenes=[{"visual":"Yağmur yağıyor","duration":4}]
            self.assertEqual(plan(scenes,root),[])
            result=plan(scenes,root,generate_missing=True)
            self.assertEqual(len(result),1)
            p=Path(result[0]["file"])
            original=p.read_bytes()
            self.assertEqual(plan(scenes,root,generate_missing=True),result)
            self.assertEqual(p.read_bytes(),original)
