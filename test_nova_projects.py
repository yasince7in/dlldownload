import tempfile, unittest
from nova_projects import Projects

class ProjectsTest(unittest.TestCase):
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as root:
            p=Projects(root)
            key=p.create("Film")["id"]
            a=p.add_scene(key,"First")
            b=p.add_scene(key,"Second")
            clip="a"*32
            p.attach_clip(key,a["id"],clip)
            p.attach_clip(key,a["id"],clip)
            restored=Projects(root).load(key)
            self.assertEqual([s["id"] for s in restored["scenes"]],[a["id"],b["id"]])
            self.assertEqual(restored["scenes"][0]["clips"],[clip])
    def test_invalid_path(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):Projects(root).load("../bad")
