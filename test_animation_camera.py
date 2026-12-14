import unittest
from unittest.mock import MagicMock
from animation_camera import configure_camera
class CameraTests(unittest.TestCase):
    def test_close(self):
        bpy=MagicMock()
        scene=MagicMock()
        camera=MagicMock()
        camera.type="CAMERA"
        target=MagicMock()
        bpy.data.objects.get.side_effect={"Cam":camera,"Actor":target}.get
        camera.constraints.get.return_value=None
        configure_camera(scene,bpy,{"camera":"Cam","target":"Actor","preset":"close"})
        self.assertEqual(camera.data.lens,85)
        self.assertEqual(camera.data.dof.aperture_fstop,2.8)
        self.assertIs(scene.camera,camera)
        with self.assertRaises(ValueError):
            configure_camera(scene,bpy,{"camera":"Cam","target":"Actor","lens":float("nan")})
