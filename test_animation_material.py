import unittest
from unittest.mock import MagicMock
from animation_material import apply_materials
class MaterialTests(unittest.TestCase):
    def test_metal(self):
        bpy=MagicMock()
        material=bpy.data.materials.get.return_value
        shader=MagicMock()
        shader.type="BSDF_PRINCIPLED"
        material.node_tree.nodes=[shader]
        sockets={k:MagicMock(is_linked=False) for k in ("Metallic","Roughness","Transmission Weight","IOR","Subsurface Weight","Base Color")}
        sockets["Base Color"].is_linked=True
        shader.inputs=sockets
        self.assertEqual(apply_materials(bpy,[{"material":"Body","preset":"metal","color":[1,0,0]}]),1)
        self.assertEqual(sockets["Metallic"].default_value,1.0)
        self.assertNotEqual(sockets["Base Color"].default_value,(1,0,0,1))
