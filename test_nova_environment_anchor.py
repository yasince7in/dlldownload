import tempfile
import unittest
from pathlib import Path
from nova_environment_memory import EnvironmentMemory

class EnvironmentAnchorTest(unittest.TestCase):
    def test_anchor_stays_fixed_and_speakers_are_isolated(self):
        with tempfile.TemporaryDirectory() as tmp:
            memory=EnvironmentMemory(tmp,extract=lambda clip,path:path.write_bytes(clip))
            a={"scene_group":"room","speaker":"Riza"}
            b={"scene_group":"room","speaker":"Ali"}
            self.assertIsNone(memory.anchor(a))
            memory.remember(a,b"first")
            memory.remember(a,b"second")
            memory.remember(b,b"other")
            self.assertEqual(memory.anchor(a).read_bytes(),b"first")
            self.assertEqual(memory.reference(a).read_bytes(),b"second")
            self.assertEqual(memory.anchor(b).read_bytes(),b"other")
            self.assertNotEqual(memory.anchor(a),memory.reference(a))
