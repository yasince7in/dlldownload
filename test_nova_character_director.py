import unittest,tempfile
from nova_scene_split import split

class CharacterDirectorTest(unittest.TestCase):
    def test_speaker_switch(self):
        plan={"scenes":[{"seconds":5,"dialogue":[{"character":"Riza","text":"Merhaba"},{"character":"Nuri","text":"Selam"},{"character":"Riza","text":"Nasılsın"}]}]}
        with tempfile.TemporaryDirectory() as tmp:
            result=split(plan,{},tmp,builder=lambda *a,**k:{"duration":1})
        shots=result["scenes"]
        self.assertEqual([s["speaker"] for s in shots],["Riza","Nuri","Riza"])
        self.assertTrue(all(not s["continuity"] for s in shots))
        self.assertEqual([s["dialogue"][0]["text"] for s in shots],["Merhaba","Selam","Nasılsın"])
    def test_long_same_speaker(self):
        with tempfile.TemporaryDirectory() as tmp:
            result=split({"scenes":[{"seconds":8,"dialogue":[{"character":"Riza","text":"bir iki üç dört beş altı"}]}]}, {},tmp,builder=lambda lines,*a,**k:{"duration":len(lines[0]["text"].split())*1.5})
        self.assertFalse(result["scenes"][0]["continuity"])
        self.assertTrue(all(s["continuity"] for s in result["scenes"][1:]))
