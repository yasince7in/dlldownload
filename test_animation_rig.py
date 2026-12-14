import unittest
from unittest.mock import MagicMock
from animation_rig import schedule

class RigTests(unittest.TestCase):
    def test_schedule(self):
        bpy=MagicMock()
        rig=bpy.data.objects.get.return_value
        rig.type="ARMATURE"
        rig.name="Riza"
        action=bpy.data.actions.get.return_value
        action.name="Walk"
        spec=[{"rig":"Riza","clips":[{"action":"Walk","start":0,"duration":2}]}]
        self.assertEqual(schedule(spec,bpy),61)
        rig.animation_data_create.return_value.nla_tracks.new.return_value.strips.new.assert_called_once_with("Walk",1,action)
        bpy.data.actions.get.return_value=None
        with self.assertRaises(ValueError): schedule(spec,bpy)
