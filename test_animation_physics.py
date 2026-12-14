import unittest
from unittest.mock import MagicMock
from animation_physics import apply_physics
class PhysicsTests(unittest.TestCase):
    def test_body(self):
        scene,bpy=MagicMock(),MagicMock()
        body=bpy.data.objects.get.return_value.rigid_body
        self.assertEqual(apply_physics(scene,bpy,{"bodies":[{"object":"Ball","mass":2,"restitution":.8}]}),1)
        self.assertEqual(body.mass,2)
        self.assertEqual(body.restitution,.8)
        self.assertEqual(scene.gravity,(0,0,-9.81))
        with self.assertRaises(ValueError):
            apply_physics(scene,bpy,{"bodies":[{"object":"Ball","mass":-1}]})
