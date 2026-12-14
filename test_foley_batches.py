import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from foley import mix_effects
class BatchTests(unittest.TestCase):
    def test_batches(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"out.mp4"
            with patch("foley._mix_batch",side_effect=lambda v,e,o:Path(o).write_bytes(b"video")) as m:
                mix_effects("input.mp4",[{}]*65,p)
                self.assertEqual([len(c.args[1]) for c in m.call_args_list],[32,32,1])
                self.assertEqual(p.read_bytes(),b"video")
