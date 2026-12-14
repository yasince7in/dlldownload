import unittest
from unittest.mock import MagicMock
from animation_render import configure

class RenderTests(unittest.TestCase):
    def test_settings(self):
        scene=MagicMock()
        configure(scene,1920,1080,128)
        self.assertEqual(scene.render.engine,"CYCLES")
        self.assertEqual(scene.cycles.samples,128)
        self.assertTrue(scene.cycles.use_denoising)
        self.assertEqual(scene.view_settings.view_transform,"AgX")
        scene.camera=None
        with self.assertRaises(ValueError): configure(scene)
