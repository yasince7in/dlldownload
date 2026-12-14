import unittest
from nova_hardware_fingerprint import fingerprint

class FingerprintTests(unittest.TestCase):
    def test_free_memory_does_not_change_identity(self):
        a={"name":"GPU","total_mib":24000,"free_mib":1000}
        b=dict(a,free_mib=20000)
        self.assertEqual(fingerprint([a],"550"),fingerprint([b],"550"))
        self.assertNotEqual(fingerprint([a],"550"),fingerprint([a],"551"))
        self.assertNotEqual(fingerprint([a],"550"),fingerprint([dict(a,total_mib=12000)],"550"))
    def test_missing_identity(self):
        self.assertIsNone(fingerprint([], "550"))
        self.assertIsNone(fingerprint([{"name":"GPU","total_mib":24000}],None))
