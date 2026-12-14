import unittest
from nova_visual_inspector import CHECKS,validate,instruction
class VisualInspectorTest(unittest.TestCase):
    def test_failure(self):
        v={"accepted":True,"feedback":"repair","checks":dict.fromkeys(CHECKS,"pass")}
        v["checks"]["identity"]="fail"
        self.assertFalse(validate(v)["accepted"])
        self.assertIn("identity",v["feedback"])
    def test_unknown(self):
        v={"accepted":True,"feedback":"","checks":dict.fromkeys(CHECKS,"unknown")}
        self.assertTrue(validate(v)["accepted"])
    def test_invalid(self):
        with self.assertRaises(ValueError):validate({"accepted":True,"feedback":"","checks":{}})
    def test_roles(self):
        self.assertIn("same-speaker reference",instruction(["candidate","same-speaker reference"]))
