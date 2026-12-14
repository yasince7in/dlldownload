import tempfile
import unittest
from pathlib import Path
from animation_world import World

class WorldTests(unittest.TestCase):
    def test_identity(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            asset=root/"riza.glb"
            asset.write_bytes(b"test")
            world=World(root/"world.db")
            try:
                world.register("riza","character",asset,{})
                world.save_episode("episode1",[{"assets":["riza"]}])
                with self.assertRaises(ValueError):
                    world.save_episode("episode2",[{"assets":["missing"]}])
                asset.write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    world.register("riza","character",asset,{})
            finally:
                world.close()
