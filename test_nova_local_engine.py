import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from nova_local_engine import ensure

class LocalEngineTest(unittest.TestCase):
    def test_existing_engine_reused(self):
        spawn=Mock()
        self.assertIsNone(ensure("missing","missing",probe=lambda:True,spawn=spawn))
        spawn.assert_not_called()

    def test_missing_installation(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                ensure(tmp,Path(tmp)/"python",probe=lambda:False)

    def test_failed_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"main.py").touch()
            python=root/"python"
            python.touch()
            process=Mock()
            process.poll.return_value=1
            with self.assertRaises(RuntimeError):
                ensure(root,python,probe=lambda:False,spawn=Mock(return_value=process))

    def test_successful_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"main.py").touch()
            python=root/"python"
            python.touch()
            process=Mock()
            process.poll.return_value=None
            spawn=Mock(return_value=process)
            self.assertIs(ensure(root,python,probe=Mock(side_effect=[False,True]),spawn=spawn),process)
            self.assertIn("127.0.0.1",spawn.call_args.args[0])
