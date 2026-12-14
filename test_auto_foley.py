import tempfile
import unittest
from auto_foley import prepare
class AutoFoleyTests(unittest.TestCase):
    def test_prepare(self):
        with tempfile.TemporaryDirectory() as d:
            c={"auto_foley":True,"scenes":[{"prompt":"Yağmur"},{"prompt":"Kapıyı açıyor"}]}
            result=prepare(c,["a","b"],d,measure=lambda p:5)
            self.assertEqual([x["start"] for x in result["effects"]],[0.2,5.2])
            self.assertNotIn("effects",c)
            manual=dict(c,effects=[{"file":"manual.wav"}])
            self.assertIs(prepare(manual,[],d),manual)
