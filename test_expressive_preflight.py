import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from preflight import check

class ExpressivePreflightTests(unittest.TestCase):
    def test_expressive_only(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            config={k:k for k in ("render_engine","lip_engine","quality_engine","reference","expressive_engine","voice_reference")}
            for value in config.values(): (root/value).touch()
            config["thresholds"]={"identity":0.8}
            (root/"project.local.json").write_text(json.dumps(config))
            with patch("preflight.shutil.which",side_effect=lambda n: None if n=="piper" else n):
                self.assertTrue(check(root)["ready"])
                (root/"voice_reference").unlink()
                self.assertFalse(check(root)["ready"])
