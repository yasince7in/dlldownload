import tempfile
import unittest
import json
from pathlib import Path
from unittest.mock import patch
from studio_jobs import StudioJobs
class StudioPaceTests(unittest.TestCase):
    def test_pace(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"project.local.json").write_text("{}")
            job=StudioJobs(root)
            scene={"prompt":"Oda","dialogue":"Merhaba","pace":0.8}
            with patch("studio_jobs.subprocess.Popen"):
                job.start([scene])
                self.assertEqual(json.loads((job.workspace/"project.json").read_text())["scenes"][0]["pace"],0.8)
            with self.assertRaises(ValueError): StudioJobs(root).start([dict(scene,pace=5)])
