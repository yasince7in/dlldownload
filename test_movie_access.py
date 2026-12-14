import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from studio_jobs import StudioJobs
class MovieAccessTests(unittest.TestCase):
    def test_completed(self):
        with tempfile.TemporaryDirectory() as d:
            jobs=StudioJobs(d)
            jobs.workspace.mkdir()
            (jobs.workspace/"progress.json").write_text("{}")
            movie=jobs.workspace/"movie.mp4"
            movie.touch()
            self.assertIsNone(jobs.movie())
            jobs.process=Mock()
            jobs.process.poll.return_value=0
            self.assertEqual(jobs.movie(),movie)
            jobs.process.poll.return_value=None
            self.assertIsNone(jobs.movie())
