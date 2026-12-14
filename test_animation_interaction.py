import unittest
from animation_interaction import compile_dialogue
class InteractionTests(unittest.TestCase):
    def test_turns(self):
        turns=[{"speaker":"Riza","dialogue":"Merhaba","duration":2},{"speaker":"Ali","dialogue":"Selam","duration":1}]
        result=compile_dialogue(["Riza","Ali"],turns)
        self.assertEqual(result["duration"],3.3)
        self.assertEqual(result["turns"][1]["start"],2.3)
        self.assertEqual(result["turns"][0]["listeners"][0]["actor"],"Ali")
        self.assertEqual(result["turns"][1]["listeners"][0]["target"],"Ali")
        with self.assertRaises(ValueError): compile_dialogue(["Riza","Ali"],[dict(turns[0],speaker="Unknown")])
