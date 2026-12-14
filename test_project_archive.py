import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from project_archive import archive,resolve_movie
class ArchiveTests(unittest.TestCase):
    def test_archive(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            movie=root/"movie.mp4"
            movie.write_bytes(b"film")
            (root/"progress.json").write_text(json.dumps({"movie_sha256":hashlib.sha256(b"film").hexdigest()}))
            self.assertEqual(len(archive(root)),1)
            self.assertEqual(resolve_movie(root,"movie.mp4"),movie)
            self.assertIsNone(resolve_movie(root,"../movie.mp4"))
            movie.write_bytes(b"changed")
            self.assertIsNone(resolve_movie(root,"movie.mp4"))
