import tempfile
import unittest
from pathlib import Path
from xtts_runner import run

class XTTSValidationTests(unittest.TestCase):
    def test_missing_assets(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaisesRegex(ValueError,"Missing XTTS asset"):
                run("Merhaba",root/"ref.wav",root/"out.wav",1,root)
            with self.assertRaises(ValueError):
                run("a"*16001,root/"ref.wav",root/"out.wav",1,root)
