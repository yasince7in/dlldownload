import unittest,tempfile
from nova_scene_split import split
class SplitTest(unittest.TestCase):
    def test_dialogue(self):
        def builder(lines,profiles,folder,piper):
            return {"duration":len(lines[0]["text"].split())*1.5}
        with tempfile.TemporaryDirectory() as tmp:
            p=split({"scenes":[{"seconds":10,"dialogue":[{"character":"Riza","text":"bir iki üç dört beş altı"}]}]}, {},tmp,builder=builder)
            self.assertEqual(" ".join(s["dialogue"][0]["text"] for s in p["scenes"]),"bir iki üç dört beş altı")
            self.assertTrue(all(s["seconds"]<=5 for s in p["scenes"]))
    def test_silent(self):
        p=split({"scenes":[{"seconds":12}]},{},".")
        self.assertEqual(len(p["scenes"]),3)
        self.assertEqual(sum(s["seconds"] for s in p["scenes"]),12)
