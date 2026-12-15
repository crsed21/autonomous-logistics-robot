from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([

        Node(
            package='pointcloud_to_laserscan',
            executable='pointcloud_to_laserscan_node',
            name='left_depth_to_scan',
            output='screen',
            parameters=[{
                'target_frame': 'base_link',
                'min_height': 0.05,
                'max_height': 0.50,
                'angle_min': -3.14,
                'angle_max': 3.14,
                'angle_increment': 0.0058,
                'range_min': 0.3,
                'range_max': 8.0,
                'use_inf': True,
                'inf_epsilon': 1.0,
                'concurrency_level': 1,
                'use_intensity': False }],
            remappings=[
                ('cloud_in', '/camera2/camera2/depth/color/points'),
                ('scan', '/camera_left/scan_filtered')
            ]
        ),
        Node(
            package='pointcloud_to_laserscan',
            executable='pointcloud_to_laserscan_node',
            name='right_depth_to_scan',
            output='screen',
            parameters=[{
                'target_frame': 'base_link',
                'min_height': 0.05,
                'max_height': 0.50,
                'angle_min': -3.14,
                'angle_max': 3.14,

                'angle_increment': 0.0058,
                'range_min': 0.3,
                'range_max': 8.0,
                'use_inf': True,
                'inf_epsilon': 1.0,
                'concurrency_level': 1,
                'use_intensity': False,
            }],
            remappings=[
                ('cloud_in', '/camera1/camera1/depth/color/points'),
                ('scan', '/camera_right/scan_filtered')
            ]
        )
    ])
