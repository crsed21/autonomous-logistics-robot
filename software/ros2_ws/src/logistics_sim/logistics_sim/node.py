"""ROS 2 wrapper with a private simulation command topic and odometry tree."""

import math

import rclpy
from geometry_msgs.msg import TransformStamped, Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from sensor_msgs.msg import JointState
from tf2_ros import TransformBroadcaster

from .model import Robot


class Simulation(Node):
    def __init__(self):
        super().__init__("logistics_sim")
        self.robot = Robot()
        self.command = (0.0, 0.0)
        self.previous = self.get_clock().now()
        self.received = self.previous
        self.odom = self.create_publisher(Odometry, "sim/odom", 10)
        self.joints = self.create_publisher(JointState, "sim/joint_states", 10)
        self.transforms = TransformBroadcaster(self)
        self.create_subscription(Twist, "sim/cmd_vel", self.receive, 1)
        self.create_timer(0.02, self.update)

    def receive(self, message):
        command = (message.linear.x, message.angular.z)
        self.command = command if all(map(math.isfinite, command)) else (0.0, 0.0)
        self.received = self.get_clock().now()

    def update(self):
        now = self.get_clock().now()
        elapsed = (now - self.previous).nanoseconds / 1e9
        self.previous = now
        age = (now - self.received).nanoseconds / 1e9
        if not 0 <= age < 0.5 or not 0 <= elapsed <= 0.5:
            self.command = (0.0, 0.0)
        speed, turn = self.robot.step(*self.command, max(0.0, elapsed))
        odom = Odometry()
        odom.header.stamp = now.to_msg()
        odom.header.frame_id = "sim_odom"
        odom.child_frame_id = "sim_base_link"
        pose = odom.pose.pose
        pose.position.x = self.robot.x
        pose.position.y = self.robot.y
        pose.orientation.z = math.sin(self.robot.yaw / 2)
        pose.orientation.w = math.cos(self.robot.yaw / 2)
        odom.twist.twist.linear.x = speed
        odom.twist.twist.angular.z = turn
        self.odom.publish(odom)

        transform = TransformStamped()
        transform.header = odom.header
        transform.child_frame_id = odom.child_frame_id
        transform.transform.translation.x = self.robot.x
        transform.transform.translation.y = self.robot.y
        transform.transform.rotation = pose.orientation
        self.transforms.sendTransform(transform)

        joints = JointState()
        joints.header.stamp = odom.header.stamp
        joints.name = ["front_left", "rear_left", "front_right", "rear_right"]
        joints.position = [self.robot.left_angle] * 2 + [self.robot.right_angle] * 2
        self.joints.publish(joints)


def main():
    rclpy.init()
    node = Simulation()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
