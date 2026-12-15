# Software

Start with the [reconstructed simulator](ros2_ws/README.md) for an independent build and motion tests.

The [final thesis](../docs/thesis/thesis.pdf#page=99) includes ten source listings. The files in `recovered/` were extracted from those listings. PDF line wrapping, punctuation, and identifiable syntax errors were corrected. Recovered filenames are descriptive where the thesis does not specify the original filename.

| Appendix | PDF pages | Recovered file |
| --- | --- | --- |
| A | [99–100](../docs/thesis/thesis.pdf#page=99) | [Depth clouds to laser scans](recovered/launch/depth_to_scan.launch.py) |
| B | [101–104](../docs/thesis/thesis.pdf#page=101) | [Robot hardware bring-up](recovered/launch/launch_robot_imu.launch.py) |
| C | [105–106](../docs/thesis/thesis.pdf#page=105) | [Gazebo Classic simulation](recovered/launch/launch_sim.launch.py) |
| D | [107–110](../docs/thesis/thesis.pdf#page=107) | [Nav2 localization](recovered/launch/localization_launch.py) |
| E | [111–116](../docs/thesis/thesis.pdf#page=111) | [Nav2 navigation servers](recovered/launch/navigation_launch.py) |
| F | [117](../docs/thesis/thesis.pdf#page=117) | [SLAM Toolbox mapping](recovered/launch/online_async_launch.py) |
| G | [118](../docs/thesis/thesis.pdf#page=118) | [Gamepad control](recovered/launch/joystick.launch.py) |
| H | [119–125](../docs/thesis/thesis.pdf#page=119) | [DDSM motor hardware interface](recovered/driver/ddsm_hardware_interface.cpp) |
| I | [126–127](../docs/thesis/thesis.pdf#page=126) | [LD19 LiDAR bring-up](recovered/launch/lidar.launch.py) |
| J | [128–129](../docs/thesis/thesis.pdf#page=128) | [Dual RealSense camera bring-up](recovered/launch/dual_camera.launch.py) |

## Reconstruction status

- The appendix omits package manifests, controller and navigation YAML, the robot's Xacro description, the simulation world, the C++ driver header and plugin metadata, and the complete ESP32 firmware. The listings need these assets before a full build.
- The dual-camera listing references an undefined transform callback. The recovered file leaves that callback out. Publish measured camera transforms through the robot description. Pass a serial number for each camera when both are connected.
- `launch_robot_imu.launch.py` starts the core controllers and EKF. The printed serial arguments are unused. Run the micro-ROS agent separately and set the motor port in the hardware interface configuration.
- The [standalone drive calculations](ros2_ws/src/logistics_sim/logistics_sim/drive_math.py) and [example parameters](examples/config/) are reconstructions from the design chapters. The example EKF takes the IMU yaw rate, with absolute IMU orientation disabled as described in the thesis.

See the [implementation guide](../docs/implementation-guide.md) for the build layout, bring-up sequence, and validation steps.
