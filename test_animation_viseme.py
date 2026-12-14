import unittest
from animation_viseme import compile_visemes,GROUPS
class VisemeTests(unittest.TestCase):
    def test_timing(self):
        shapes={g:g for g in GROUPS}
        tracks=compile_visemes([{"phoneme":"m","start":0,"end":0.2},{"phoneme":"a","start":0.2,"end":0.4}],"Actor",shapes)
        closed=next(t for t in tracks if t["shape"]=="closed")
        self.assertEqual([k["value"] for k in closed["keys"]],[1,0,0])
        opened=next(t for t in tracks if t["shape"]=="open")
        self.assertEqual([k["value"] for k in opened["keys"]],[0,1,0])
