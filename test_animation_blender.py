import unittest
from unittest.mock import MagicMock
from animation_blender import animate
class BlenderBridgeTests(unittest.TestCase):
    def test_keyframes(self):
        bpy=MagicMock()
        obj=MagicMock()
        bpy.data.objects.get.return_value=obj
        end=animate({"fps":30,"tracks":[{"object":"Riza","keys":[{"time":0,"position":[0,0,0]},{"time":1,"position":[2,0,0],"rotation":[0,0,1]}]}]},bpy)
        self.assertEqual(end,31)
        self.assertEqual(obj.keyframe_insert.call_count,3)
        self.assertEqual(bpy.context.scene.frame_end,31)
