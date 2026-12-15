from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    ldlidar_node = Node(
        package='ldlidar_stl_ros2',
        executable='ldlidar_stl_ros2_node',
        name='LD19',
        output='screen',
        parameters=[
            {'product_name':           'LDLiDAR_LD19'},
            {'topic_name':             '/scan'},
            {'frame_id':               'laser_frame'},
            {'port_name':              '/dev/ttyUSB2'},
            {'port_baudrate':          230400},
            {'enable_angle_crop_func': True},
            {'angle_crop_min':         180.0},
            {'angle_crop_max':         270.0},
        ]
    )

    base_link_to_laser_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_link_to_laser',
        arguments=[
            '--x',         '0',
            '--y',         '0',
            '--z',         '0.18',
            '--roll',      '0',
            '--pitch',     '0',
            '--yaw',       '0',
            '--frame-id',  'base_link',
            '--child-frame-id', 'laser_frame',
        ]
    )

    tf2_buffer_server = Node(

        package='tf2_ros',
        executable='buffer_server',
        name='tf2_buffer_server',
        output='screen',
        parameters=[
            {'cache_time': 30.0}
        ]
    )

    return LaunchDescription([
        ldlidar_node,
        base_link_to_laser_tf,
        tf2_buffer_server,
    ])
