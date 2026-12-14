import unittest
from local_ai import parse_outline
class EmotionTests(unittest.TestCase):
    def test_emotion(self):
        s={"visual":"Oda","camera":"Yakın","dialogue":"Merhaba","emotion":"sad"}
        result=parse_outline({"scenes":[s]},"Ali","ses")["scenes"][0]
        self.assertEqual(result["pace"],0.8)
        self.assertEqual(result["dialogue"],"Merhaba")
        self.assertEqual(parse_outline({"scenes":[dict(s,emotion=[])]},"Ali","ses")["scenes"][0]["pace"],1.0)
