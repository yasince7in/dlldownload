import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import nova_bootstrap as n


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.drive = Path(self.temp.name) / "NovaStudio"
        for folder in n.FOLDERS:
            (self.drive / folder).mkdir(parents=True)

    def populate(self):
        for file in n.WEIGHTS:
            p = self.drive / "models/liveportrait" / file
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"x" * 2048)
        for file in n.MOTION:
            with zipfile.ZipFile(self.drive / "models/motion" / file, "w") as z:
                z.writestr("model", "test")

    @patch.object(n, "has_gpu", return_value=False)
    def test_missing_and_ready_status(self, gpu):
        self.assertEqual(len(n.status(self.drive)["portrait_missing"]), 8)
        self.assertEqual(len(n.status(self.drive)["motion_missing"]), 3)
        self.populate()
        self.assertFalse(n.status(self.drive)["portrait_missing"])
        self.assertFalse(n.status(self.drive)["motion_missing"])

    @patch.object(n, "has_gpu", return_value=False)
    @patch.object(n, "prepare_portrait")
    @patch.object(n, "run")
    def test_cpu_existing_assets_no_install(self, run, portrait, gpu):
        self.populate()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(n.main(["--drive", str(self.drive)]), 0)
        run.assert_not_called()
        portrait.assert_not_called()

    @patch.object(n, "has_gpu", return_value=True)
    @patch.object(n, "prepare_portrait")
    def test_prepare_only_skips_gpu(self, portrait, gpu):
        self.populate()
        with contextlib.redirect_stdout(io.StringIO()):
            n.main(["--drive", str(self.drive), "--prepare-only"])
        portrait.assert_not_called()

    @patch.object(n, "has_gpu", return_value=True)
    @patch.object(n, "prepare_portrait")
    def test_gpu_dispatch(self, portrait, gpu):
        self.populate()
        with contextlib.redirect_stdout(io.StringIO()):
            n.main(["--drive", str(self.drive)])
        portrait.assert_called_once()

    def test_reject_git_lfs_pointer_and_invalid_task(self):
        p = self.drive / "bad"
        p.write_bytes(b"version https://git-lfs" + b"x" * 2048)
        self.assertFalse(n.weight_ok(p))
        self.assertFalse(n.task_ok(p))

    def test_link_keeps_existing_weights(self):
        self.populate()
        source = self.drive / "models/liveportrait"
        target = self.drive / "local"
        target.mkdir()
        file = target / n.WEIGHTS[0]
        file.parent.mkdir(parents=True)
        file.write_bytes(b"y" * 2048)
        n.link_weights(source, target)
        n.link_weights(source, target)
        self.assertEqual(file.read_bytes(), b"y" * 2048)
        self.assertTrue((target / n.WEIGHTS[1]).is_symlink())

    @patch.object(n, "prepare_models")
    @patch.object(n, "has_gpu", return_value=False)
    def test_status_read_only(self, gpu, prepare):
        with contextlib.redirect_stdout(io.StringIO()):
            n.main(["--drive", str(self.drive), "--status"])
        prepare.assert_not_called()


if __name__ == "__main__":
    unittest.main()

