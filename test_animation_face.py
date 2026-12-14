import unittest
from unittest.mock import MagicMock
from animation_face import animate_face
class FaceTests(unittest.TestCase):
    def test_blink(self):
        bpy=MagicMock()
        obj=bpy.data.objects.get.return_value
        obj.type="MESH"
        obj.name="Actor"
        shape=obj.data.shape_keys.key_blocks.get.return_value
        track={"object":"Actor","shape":"Blink","keys":[{"time":0,"value":0},{"time":0.1,"value":1},{"time":0.2,"value":0}]}
        self.assertEqual(animate_face(bpy,[track]),7)
        self.assertEqual(shape.keyframe_insert.call_count,3)
        with self.assertRaises(ValueError):
            animate_face(bpy,[dict(track,keys=[{"time":0,"value":2}])])
