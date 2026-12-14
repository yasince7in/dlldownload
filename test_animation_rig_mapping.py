import unittest
from animation_rig_mapping import map_bones

class RigMappingTests(unittest.TestCase):
    def test_mixamo(self):
        result=map_bones(["mixamorig:LeftArm","mixamorig:RightUpLeg","mixamorig:Hips"])
        self.assertEqual(result["mapping"]["left_upper_arm"],"mixamorig:LeftArm")
        self.assertEqual(result["mapping"]["right_thigh"],"mixamorig:RightUpLeg")
        self.assertEqual(result["mapping"]["hips"],"mixamorig:Hips")
    def test_rigify(self):
        result=map_bones(["DEF-upper_arm.L","DEF-forearm.R"])
        self.assertEqual(result["mapping"]["left_upper_arm"],"DEF-upper_arm.L")
        self.assertEqual(result["mapping"]["right_forearm"],"DEF-forearm.R")
    def test_ambiguity(self):
        result=map_bones(["LeftArm","upper_arm.L"])
        self.assertNotIn("left_upper_arm",result["mapping"])
        self.assertEqual(len(result["ambiguous"]["left_upper_arm"]),2)
