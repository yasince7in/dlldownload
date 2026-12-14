import tempfile
import unittest
from pathlib import Path
from effect_director import plan
class DirectorTests(unittest.TestCase):
    def test_plan(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/"rain.wav").touch()
            (Path(d)/"door.wav").touch()
            result=plan([{"visual":"YAĞMUR yağıyor","duration":4},{"visual":"Kapıyı açıyor","duration":3}],d)
            self.assertEqual([Path(x["file"]).name for x in result],["rain.wav","door.wav"])
            self.assertEqual([x["start"] for x in result],[0.2,4.2])
            with self.assertRaises(ValueError): plan([{"duration":float("nan")}],d)
