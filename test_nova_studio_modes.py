import unittest
from nova_studio_modes import capabilities, select_mode
from nova_engine_router import route

class StudioModesTest(unittest.TestCase):
    def test_existing_engines(self):
        self.assertEqual(route({}, {"wan": True}), "wan")
        self.assertEqual(route({"kind":"fire_asset"}, {"blender_fire":True}), "blender_fire")

    def test_planned_is_not_ready(self):
        self.assertEqual(capabilities({"mediapipe":True})["live"]["status"], "planned")
        with self.assertRaises(RuntimeError):
            select_mode("live", {"mediapipe":True})

    def test_missing_engine(self):
        self.assertEqual(capabilities({})["cinema"]["status"], "unavailable")
        with self.assertRaises(RuntimeError):
            select_mode("cinema", {})

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            select_mode("invalid", {})

    def test_fire_dialogue(self):
        with self.assertRaises(ValueError):
            route({"kind":"fire_asset","dialogue":"hello"}, {"blender_fire":True})
