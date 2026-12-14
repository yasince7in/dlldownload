import unittest
from unittest.mock import MagicMock
from animation_gaze import apply_gaze
class GazeTests(unittest.TestCase):
    def test_gaze(self):
        bpy=MagicMock()
        rig=MagicMock(type="ARMATURE")
        target=MagicMock()
        bpy.data.objects.get.side_effect={"Rig":rig,"Partner":target}.get
        bone=rig.pose.bones.get.return_value
        bone.constraints.get.return_value=None
        track={"rig":"Rig","bone":"Head","target":"Partner","keys":[{"time":0,"value":0},{"time":1,"value":1}]}
        self.assertEqual(apply_gaze(bpy,[track]),31)
        c=bone.constraints.new.return_value
        self.assertIs(c.target,target)
        self.assertEqual(c.keyframe_insert.call_count,2)
        with self.assertRaises(ValueError): apply_gaze(bpy,[track,track])
