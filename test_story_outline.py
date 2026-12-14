import unittest
from local_ai import parse_outline

class OutlineTests(unittest.TestCase):
    def test_dialogue(self):
        result=parse_outline({"scenes":[{"visual":"Kitchen","camera":"Close-up","dialogue":"Nereye gidiyon?"}]},"Riza","Anatolian")
        scene=result["scenes"][0]
        self.assertEqual(scene["dialogue"],"Nereye gidiyon?")
        self.assertNotIn(scene["dialogue"],scene["prompt"])
        self.assertEqual(scene["character"],"default")
    def test_invalid(self):
        for data in ({}, {"scenes":["old"]}, {"scenes":[{"visual":"x","camera":"x","dialogue":""}]}):
            with self.assertRaises(ValueError):
                parse_outline(data,"a","b")
