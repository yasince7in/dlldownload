import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from nova_model_installer import install

class Response(io.BytesIO):
    def geturl(self): return "https://example.com/model"

class InstallerTest(unittest.TestCase):
    def test_install_and_cache(self):
        data=b"test model"
        asset={"path":"models/test.safetensors","url":"https://example.com/model","size":len(data),"sha256":hashlib.sha256(data).hexdigest()}
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(install(root,asset,lambda *a,**k:Response(data))["status"],"installed")
            self.assertEqual(install(root,asset,None)["status"],"cached")
            with self.assertRaises(ValueError):
                install(root,{**asset,"sha256":"0"*64},lambda *a,**k:Response(data))
            self.assertEqual((Path(root)/asset["path"]).read_bytes(),data)
            with self.assertRaises(ValueError):
                install(root,{**asset,"path":"../escape"},None)

class LockRegressionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.dest = self.root / "model.bin"
        self.data = b"verified model"
        self.asset = {"path": self.dest.name, "url": "https://example.com/model",
                      "size": len(self.data), "sha256": hashlib.sha256(self.data).hexdigest()}

    def test_both_installers_share_destination_lock(self):
        from nova_model_installer import model_lock, install_resumable
        from unittest.mock import Mock
        opener = Mock()
        with model_lock(self.dest):
            for installer in (install, install_resumable):
                for asset in (self.asset, {**self.asset, "sha256": "0"*64}):
                    with self.assertRaises(OSError):
                        installer(self.root, asset, opener)
        opener.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_process_exit_releases_lock(self):
        import subprocess
        import sys
        from nova_model_installer import model_lock
        code = ("import os, sys; from pathlib import Path; "
                "from nova_model_installer import model_lock; "
                "lock = model_lock(Path(sys.argv[1])); lock.__enter__(); os._exit(0)")
        subprocess.run([sys.executable, "-c", code, str(self.dest)],
                       cwd=Path(__file__).resolve().parent, check=True, timeout=20)
        with model_lock(self.dest):
            self.assertTrue(self.dest.with_name(self.dest.name+".download.lock").exists())

    def test_callback_failure_does_not_break_install(self):
        from nova_model_installer import install_resumable
        class ResumableResponse(Response):
            def getcode(self): return 200
        events = []
        def progress(event):
            events.append(event["status"])
            raise RuntimeError("UI disconnected")
        opener = lambda *a, **k: ResumableResponse(self.data)
        self.assertEqual(install_resumable(self.root, self.asset, opener, progress)["status"], "installed")
        self.assertEqual(self.dest.read_bytes(), self.data)
        self.assertEqual(install_resumable(self.root, self.asset, None, progress)["status"], "cached")
        self.assertIn("verifying", events)
        self.assertEqual(events[-1], "cached")

class RestartDiskTest(unittest.TestCase):
    def test_restart_reuses_partial_disk_space(self):
        from nova_model_installer import install_resumable
        from unittest.mock import patch
        from types import SimpleNamespace
        class FullResponse(Response):
            def getcode(self): return 200
        data=b"verified model"
        checksum=hashlib.sha256(data).hexdigest()
        asset={"path":"model.bin","url":"https://example.com/model","size":len(data),"sha256":checksum}
        with tempfile.TemporaryDirectory() as root:
            partial=Path(root)/("model.bin."+checksum+".part")
            partial.write_bytes(data[:5])
            free=64*1024*1024+len(data)-5
            with patch("nova_model_installer.shutil.disk_usage",return_value=SimpleNamespace(free=free)):
                result=install_resumable(root,asset,lambda *a,**k:FullResponse(data))
            self.assertEqual(result["status"],"installed")
            self.assertEqual((Path(root)/"model.bin").read_bytes(),data)
            self.assertFalse(partial.exists())

if __name__=="__main__": unittest.main()
