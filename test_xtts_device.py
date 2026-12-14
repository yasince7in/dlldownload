import unittest
from xtts_runner import select_device

class DeviceTests(unittest.TestCase):
    def test_selection(self):
        self.assertEqual(select_device("auto",True),"cuda")
        self.assertEqual(select_device("auto",False),"cpu")
        self.assertEqual(select_device("cpu",True),"cpu")
        self.assertEqual(select_device("cuda",True),"cuda")
        with self.assertRaises(RuntimeError): select_device("cuda",False)
        with self.assertRaises(ValueError): select_device("invalid",True)
