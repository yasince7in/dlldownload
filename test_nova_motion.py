import tempfile, unittest, json
from pathlib import Path
try:
    import cv2
    import numpy as np
except ImportError:
    cv2=None
from nova_motion import estimate

@unittest.skipIf(cv2 is None,"OpenCV unavailable")
class MotionTest(unittest.TestCase):
    def test_translation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);v=p/"test.avi"
            writer=cv2.VideoWriter(str(v),cv2.VideoWriter_fourcc(*"MJPG"),24,(320,240))
            self.assertTrue(writer.isOpened())
            img=np.random.default_rng(42).integers(0,256,(240,320,3),dtype=np.uint8)
            try:
                for i in range(8):
                    writer.write(cv2.warpAffine(img,np.float32([[1,0,i*2],[0,1,i]]),(320,240)))
            finally:writer.release()
            data=json.loads(estimate(v,p/"motion.json").read_text())
            self.assertEqual(len(data["frames"]),8)
            self.assertTrue(data["frames"][-1]["valid"])
            self.assertAlmostEqual(data["frames"][-1]["matrix"][0][2],14,delta=2)
            self.assertAlmostEqual(data["frames"][-1]["matrix"][1][2],7,delta=2)
