import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from studio_jobs import StudioJobs

class StudioJobsTests(unittest.TestCase):
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            jobs=StudioJobs(d)
            self.assertEqual(jobs.status()["state"],"idle")
            with self.assertRaises(ValueError):
                jobs.start()
    @patch("studio_jobs.subprocess.Popen")
    def test_single_slot(self,popen):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/"project.local.json").write_text("{}")
            jobs=StudioJobs(d)
            popen.return_value.poll.return_value=None
            self.assertEqual(jobs.start()["state"],"running")
            with self.assertRaises(RuntimeError):
                jobs.start()
            popen.return_value.poll.return_value=0
            self.assertEqual(jobs.status()["state"],"completed")
