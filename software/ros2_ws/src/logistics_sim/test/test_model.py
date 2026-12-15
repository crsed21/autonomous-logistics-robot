import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from logistics_sim.drive_math import crc8_maxim, wheel_rpm
from logistics_sim.model import Robot


class ModelTests(unittest.TestCase):
    def test_straight(self):
        robot = Robot()
        for _ in range(500):
            robot.step(0.5, 0, 0.02)
        self.assertAlmostEqual(robot.x, 95 * math.tau * 0.05 * 10 / 60)
        self.assertEqual((robot.y, robot.yaw), (0, 0))

    def test_turn(self):
        robot = Robot()
        robot.step(0, 1, 1)
        self.assertEqual((robot.x, robot.y), (0, 0))
        self.assertGreater(robot.yaw, 0)
        self.assertAlmostEqual(robot.left_angle, -robot.right_angle)

    def test_arc_step_size(self):
        whole, split = Robot(), Robot()
        whole.step(0.3, 0.5, 3)
        for _ in range(150):
            split.step(0.3, 0.5, 0.02)
        for field in ("x", "y", "yaw"):
            self.assertAlmostEqual(getattr(whole, field), getattr(split, field))

    def test_command_limits(self):
        self.assertEqual(wheel_rpm(-10, 0), (-330, -330))
        self.assertEqual(wheel_rpm(10, 0), (330, 330))
        with self.assertRaises(ValueError):
            wheel_rpm(math.nan, 0)
        with self.assertRaises(ValueError):
            Robot().step(0, 0, -1)

    def test_crc(self):
        self.assertEqual(crc8_maxim(b"123456789"), 0xA1)

    def test_model_dimensions(self):
        root = ET.parse(Path(__file__).resolve().parents[1] / "urdf/robot.urdf")
        joints = root.findall("joint")
        self.assertEqual(len(joints), 4)
        for joint in joints:
            xyz = joint.find("origin").get("xyz").split()
            self.assertEqual(abs(float(xyz[1])), Robot.track / 2)
        for wheel in root.findall(".//cylinder"):
            self.assertEqual(float(wheel.get("radius")), Robot.radius)
