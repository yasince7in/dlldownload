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

    def test_timeout_terminates_and_waits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"main.py").touch()
            python=root/"python"
            python.touch()
            process=Mock()
            process.poll.return_value=None
            with self.assertRaisesRegex(TimeoutError,"nova-engine.log"):
                ensure(root,python,timeout=0,probe=lambda:False,spawn=Mock(return_value=process))
            process.terminate.assert_called_once()
            process.wait.assert_called_once_with(timeout=10)
            process.kill.assert_not_called()
            self.assertTrue((root/"nova-engine.log").is_file())

    def test_timeout_escalates_to_kill(self):
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"main.py").touch()
            python=root/"python"
            python.touch()
            process=Mock()
            process.poll.return_value=None
            process.wait.side_effect=[subprocess.TimeoutExpired("engine",10),0]
            with self.assertRaises(TimeoutError):
                ensure(root,python,timeout=0,probe=lambda:False,spawn=Mock(return_value=process))
            process.kill.assert_called_once()
            self.assertEqual(process.wait.call_count,2)

    def test_readiness_schema(self):
        import io
        from nova_local_engine import ready
        for payload, expected in [(b'{"system":{},"devices":[]}',True),
                                  (b'{"system":null,"devices":null}',False),
                                  (b'{"system":{},"devices":{}}',False),
                                  (b'invalid',False)]:
            with self.subTest(payload=payload):
                self.assertEqual(ready(opener=lambda *a, **k:io.BytesIO(payload)),expected)
