from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    model = get_package_share_path("logistics_sim") / "urdf" / "robot.urdf"
    return LaunchDescription([
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": model.read_text(encoding="utf-8")}],
             remappings=[("joint_states", "sim/joint_states")]),
        Node(package="logistics_sim", executable="simulate", output="screen"),
    ])
