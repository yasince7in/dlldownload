import unittest
from local_ai import parse_outline

class DirectorCastTests(unittest.TestCase):
    def test_cast(self):
        cast={"a":{"appearance":"red","voice":"low"},"b":{"appearance":"blue","voice":"high"}}
        scenes=[{"character":n,"visual":"room","camera":"close","dialogue":"Merhaba"} for n in cast]
        result=parse_outline({"scenes":scenes},"cast","voices",cast)
        self.assertEqual([s["character"] for s in result["scenes"]],["a","b"])
        self.assertIn("blue",result["scenes"][1]["prompt"])
        scenes[1]["character"]="unknown"
        with self.assertRaises(ValueError):
            parse_outline({"scenes":scenes},"cast","voices",cast)
