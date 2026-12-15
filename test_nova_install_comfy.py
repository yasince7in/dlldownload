import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from types import SimpleNamespace
from nova_install_comfy import install

class InstallerTest(unittest.TestCase):
    def test_invalid_revision(self):
        runner=Mock()
        with self.assertRaises(ValueError):
            install("unused","main",runner)
        runner.assert_not_called()

    def test_wrong_origin(self):
        with tempfile.TemporaryDirectory() as root:
            runner=Mock(return_value=SimpleNamespace(stdout="https://example.com/repo"))
            with self.assertRaises(ValueError):
                install(root,"a"*40,runner)
            self.assertEqual(runner.call_count,2)

    def test_dirty_checkout(self):
        with tempfile.TemporaryDirectory() as root:
            runner=Mock(side_effect=[None,SimpleNamespace(stdout="https://github.com/Comfy-Org/ComfyUI.git"),SimpleNamespace(stdout=" M main.py")])
            with self.assertRaises(RuntimeError):
                install(root,"a"*40,runner)
            self.assertEqual(runner.call_count,3)

    def test_install_checks_dependencies(self):
        with tempfile.TemporaryDirectory() as root:
            def run(args,**kwargs):
                if "get-url" in args:
                    return SimpleNamespace(stdout="https://github.com/Comfy-Org/ComfyUI.git")
                return SimpleNamespace(stdout="")
            runner=Mock(side_effect=run)
            install(root,"a"*40,runner)
            commands=[c.args[0] for c in runner.call_args_list]
            self.assertTrue(any(c[-3:]==["-m","pip","check"] for c in commands))
            self.assertTrue(any("fetch" in c for c in commands))
