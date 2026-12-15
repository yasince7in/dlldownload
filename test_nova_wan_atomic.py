import json
import tempfile
import unittest
from pathlib import Path
from nova_wan_setup import atomic_json

class AtomicManifestTest(unittest.TestCase):
    def test_replace_and_preserve_on_failure(self):
        with tempfile.TemporaryDirectory() as root:
            dest=Path(root)/"manifest.json"
            atomic_json(dest,{"revision":"old"})
            with self.assertRaises(TypeError):
                atomic_json(dest,{"bad":object()})
            self.assertEqual(json.loads(dest.read_text()),{"revision":"old"})
            self.assertEqual(list(Path(root).iterdir()),[dest])
            atomic_json(dest,{"revision":"new"})
            self.assertEqual(json.loads(dest.read_text()),{"revision":"new"})
