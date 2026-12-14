import unittest
from unittest.mock import MagicMock
from animation_lighting import apply_lighting
class LightingTests(unittest.TestCase):
    def test_night(self):
        bpy=MagicMock()
        lights={n:MagicMock(type="LIGHT") for n in ("K","F","R")}
        for light in lights.values(): light.data.type="AREA"
        bpy.data.objects.get.side_effect=lights.get
        spec={"key":"K","fill":"F","rim":"R","profile":"night","intensity":2}
        self.assertEqual(apply_lighting(bpy,spec),"night")
        self.assertEqual(lights["K"].data.energy,360)
        with self.assertRaises(ValueError): apply_lighting(bpy,dict(spec,rim="K"))
