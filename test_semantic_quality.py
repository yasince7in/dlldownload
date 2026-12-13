import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from semantic_quality import evaluate_semantics

class SemanticTests(unittest.TestCase):
    @patch("semantic_quality.subprocess.run")
    def test_scores(self, run):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "input"
            p.touch()
            thresholds = dict(identity=.8, lip_sync=.8, voice=.8)
            run.return_value.stdout = b'{"identity":0.9,"lip_sync":0.5,"voice":0.9}'
            result = evaluate_semantics(p,p,p,p,thresholds)
            self.assertTrue(result["identity_verified"])
            self.assertFalse(result["lip_sync_verified"])
            run.return_value.stdout = b'{"identity":NaN,"lip_sync":1,"voice":1}'
            with self.assertRaises(ValueError):
                evaluate_semantics(p,p,p,p,thresholds)
