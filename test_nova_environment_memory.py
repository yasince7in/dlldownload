import tempfile,unittest
from nova_environment_memory import EnvironmentMemory
class EnvironmentMemoryTest(unittest.TestCase):
    def test_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            m=EnvironmentMemory(tmp,extract=lambda clip,path:path.write_bytes(clip))
            a={"scene_group":0,"speaker":"A"}
            b={"scene_group":0,"speaker":"B"}
            m.remember(a,b"first")
            self.assertIsNone(m.reference(b))
            self.assertIsNone(m.reference({"scene_group":1,"speaker":"A"}))
            m.remember(b,b"second")
            m.remember(a,b"updated")
            self.assertEqual(m.reference(a).read_bytes(),b"updated")
            self.assertEqual(m.reference(b).read_bytes(),b"second")
