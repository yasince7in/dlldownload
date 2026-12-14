import unittest
from xtts_runner import batch
class BatchTests(unittest.TestCase):
    def test_continue(self):
        calls=[]
        def render(text,*args):
            calls.append(text)
            if text=="bad": raise ValueError("failed")
        jobs=[{"text":t,"reference":"ref.wav","output":t+".wav"} for t in ("first","bad","last")]
        result=batch(jobs,"model",render=render)
        self.assertEqual(calls,["first","bad","last"])
        self.assertEqual([r["ok"] for r in result],[True,False,True])
        with self.assertRaises(ValueError): batch([],"model",render=render)
