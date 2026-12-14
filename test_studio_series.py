import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from studio_jobs import StudioJobs

class StudioSeriesTests(unittest.TestCase):
    @patch("studio_jobs.subprocess.Popen")
    def test_long_project(self,popen):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"project.local.json").write_text("{}")
            jobs=StudioJobs(root)
            jobs.start([{"prompt":"shot","dialogue":"Merhaba"}]*101)
            self.assertTrue(popen.call_args.args[0][1].endswith("series_production.py"))
            for n in range(2):
                batch=jobs.workspace/"signature"/f"batch-{n:05}"
                batch.mkdir(parents=True)
                (batch/"progress.json").write_text(json.dumps({"scenes":{"0":{"accepted":True}}}))
            self.assertEqual(jobs.status()["approved"],2)
