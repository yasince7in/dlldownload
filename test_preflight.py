import tempfile
import unittest
from pathlib import Path
from preflight import check
class PreflightTests(unittest.TestCase):
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(check(d)["ready"])
            (Path(d)/"project.local.json").write_text("{}")
            result=check(d)
            self.assertTrue(result["configured"])
            self.assertFalse(result["ready"])
            self.assertIn("Missing setting: render_engine",result["issues"])
