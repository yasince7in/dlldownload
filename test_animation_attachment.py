import unittest
from unittest.mock import MagicMock
from animation_attachment import attach_props
class AttachmentTests(unittest.TestCase):
    def test_grip(self):
        bpy=MagicMock()
        prop=MagicMock(rigid_body=None)
        rig=MagicMock(type="ARMATURE")
        bpy.data.objects.get.side_effect={"Cup":prop,"Rig":rig}.get
        prop.constraints.get.return_value=None
        track={"object":"Cup","rig":"Rig","bone":"Hand","keys":[{"time":0,"value":0},{"time":1,"value":1}]}
        self.assertEqual(attach_props(bpy,[track]),31)
        self.assertEqual(prop.constraints.new.return_value.subtarget,"Hand")
        self.assertEqual(prop.constraints.new.return_value.keyframe_insert.call_count,2)
