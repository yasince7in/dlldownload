import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from setup_local import install
class SetupTests(unittest.TestCase):
    def test_groups(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"pyvenv.cfg").touch()
            run=Mock()
            python=install(root,["speech","face"],run)
            self.assertEqual(run.call_args.args[0],[str(python),"-m","pip","install","faster-whisper","opencv-python-headless"])
            with self.assertRaises(ValueError): install(root,["unknown"],run)
