# Build and Implement the Autonomous Logistics Robot

This guide takes the KBTU prototype from chassis assembly through simulation, mapping, and supervised navigation. The [software inventory](../software/) identifies the recovered source and the parts that still need to be supplied.

For a runnable simulation, start with the [ROS 2 package](../software/ros2_ws/README.md). Before physical testing, resolve the emergency stop and current rating discrepancies in the [engineering review](project-review.md).

## 1. Assemble the chassis

| Subsystem | Project hardware |
| --- | --- |
| Chassis | Aluminum profiles, four UGV suspension assemblies, enclosure, and printed mounts |
| Drive and power | Four DDSM115 hub motors, DDSM Driver HAT (A), USB-to-RS-485 adapter, battery, and hardware emergency stop |
| Perception | D500 kit with LD19 LiDAR and two Intel RealSense D435i depth cameras |
| Odometry and compute | MPU-9250/6500 IMU, ESP32 running micro-ROS, USB hub, and Linux computer |

1. Assemble the frame and suspension from the [assembly drawing](../hardware/drawings/robot-assembly.pdf) and the [wheel and suspension drawing](../hardware/drawings/wheel-and-suspension.pdf). Mount the wheels square to the chassis and route cables clear of the suspension travel.
2. Install the camera mounts using the [3D printing files](../hardware/3d-printing/) and [mount drawing](../hardware/drawings/camera-mount.pdf). Measure the installed positions and orientations of the cameras, LiDAR, and IMU for the URDF.
3. Compare the [electrical schematic](../hardware/drawings/electrical-schematic.pdf) with the ratings and pinouts on the actual hardware before applying power. Verify the emergency stop cuts drive power independently of ROS. Assign a unique RS-485 ID to each motor, one motor at a time, and record the mapping to wheel joints. [DDSM115 manufacturer documentation](https://www.waveshare.com/wiki/DDSM115)

## 2. Set up the ROS 2 workspace

The thesis used Gazebo Classic with `gazebo_ros2_control`. The recovered Classic launch file is a reference for that environment. For a fresh setup, use Ubuntu 24.04, ROS 2 Jazzy, and Gazebo Harmonic. Port the Classic launch and control plugin to `ros_gz` and `gz_ros2_control` for that setup. [ROS and Gazebo compatibility](https://gazebosim.org/docs/harmonic/ros_installation/) · [gz_ros2_control setup](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html)

Set up the ROS distribution first. Create `~/logistics_ws/src` and place the project packages there. This layout describes what the completed workspace should contain.

| Workspace path | Contents |
| --- | --- |
| `src/chassis_description/launch/` | Recovered launch files and the missing `rsp.launch.py` |
| `src/chassis_description/urdf/` | `chassis.xacro`, `ros2_control.xacro`, wheel joints, and sensor frames |
| `src/chassis_description/config/` | Controller, EKF, joystick, velocity multiplexer, SLAM Toolbox, and Nav2 parameters |
| `src/chassis_description/worlds/` | Hallway simulation and obstacles |
| `src/ddsm_hardware/` | Recovered driver implementation, class header, plugin XML, CMake file, and package manifest |

If the original workspace is unavailable, create `ament_cmake` packages and install the launch, config, and model directories in the chassis package. Build the driver as a shared library and register the `hardware_interface::SystemInterface` plugin with pluginlib. Derive the class declaration from the [driver implementation](../software/recovered/driver/ddsm_hardware_interface.cpp) and match the API of the chosen ROS distribution. Use the controller manager, joint state broadcaster, differential drive controller, `robot_localization`, `twist_mux`, SLAM Toolbox, and Nav2. Add the LiDAR and RealSense drivers for the hardware stage.

Start with the [EKF and multiplexer examples](../software/examples/config/). Supply the missing controller, mapping, and navigation parameters from the original project or configure them against the robot. Set wheel joint names, wheel radius and separation, hardware port, motor IDs, motor directions, and command timeouts. The thesis model uses a radius of **0.05 m** and a separation of **0.30 m**. Verify these against the physical build before tuning. Start from the installed Nav2 and SLAM Toolbox defaults for your ROS distribution and set the frames, topics, footprint, and motion limits for this chassis. [Nav2 setup guides](https://docs.nav2.org/setup_guides/index.html)

After creating the packages and adding their assets, resolve dependencies and build from the workspace root.

```bash
source /opt/ros/jazzy/setup.bash
cd ~/logistics_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

## 3. Bring up motion in simulation

1. Model the chassis in meters with mass, inertia, collision geometry, and four continuous wheel joints. Use `base_link` as the body frame. Define the LiDAR, IMU, and both camera mounting transforms with the measured offsets.
2. Start the simulator and spawn the robot with the simulated drive plugin. Use velocity command interfaces and position/velocity state interfaces for the wheel joints. Launch the joint state broadcaster and the differential drive controller.
3. Route left and right commands to the correct wheels. Check a short straight path and a turn in place before using autonomy. Compare the measured motion with the [standalone kinematics](../software/ros2_ws/src/logistics_sim/logistics_sim/drive_math.py) and the odometry. Enable simulation time consistently and verify `/clock`.
4. Route the joystick and keyboard inputs to `twist_mux`. With the recovered navigation launch, the controller publishes to `cmd_vel_nav`, the velocity smoother publishes to `cmd_vel`, and the mux routes the selected command to the drive controller. Check topic types and timeouts at every connection. The recovered launch uses an unstamped controller input. If the chosen ROS distribution expects stamped commands, adapt the configuration and remappings together.

```bash
ros2 control list_controllers
ros2 topic list -t
ros2 topic info /diff_cont/cmd_vel_unstamped -v
ros2 run tf2_ros tf2_echo odom base_link
```

Replace the command topic in the inspection command if your controller uses a different input.

## 4. Integrate the real sensors and drive

1. With the chassis supported and the wheels clear, test one motor at a time at low speed. Confirm ID, direction, feedback, command timeout, and emergency stop behavior before floor tests. Use the motor's protocol documentation to verify the recovered driver's mode command, CRC handling, and timeout behavior. The appendix driver is a reference implementation and has not been hardware validated in this repository. [DDSM115 protocol](https://www.waveshare.com/wiki/DDSM115)
2. Confirm which Linux device belongs to each USB adapter. Prefer stable serial paths under `/dev/serial/by-id/` when available. Set the motor path in the hardware configuration and the IMU path in the agent command. The `/dev/ttyUSB0`, `/dev/ttyUSB1`, and `/dev/ttyUSB2` paths in the thesis depended on that machine's device enumeration.
3. Program the ESP32 to publish calibrated gyro and acceleration samples as `sensor_msgs/msg/Imu` on `/imu/data_raw`, with correct SI units, timestamps, covariance, and `imu_link` as the frame ID. Use the micro-ROS serial transport and start the matching agent. The thesis describes Madgwick orientation estimation, while the example EKF uses only the IMU yaw rate. [micro-ROS for Arduino](https://github.com/micro-ROS/micro_ros_arduino)
4. Bring up the LiDAR on `/scan` and verify its distances and orientation in RViz. Then start the cameras by their serial numbers and use Appendix A to convert their point clouds to planar scans. Add the scan merger once all three inputs are aligned. If using a merged scan, point SLAM Toolbox, AMCL, and the obstacle layers at the same configured scan source.

```bash
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB1 --baudrate 115200
# In a second terminal with the workspace sourced
ros2 topic echo /imu/data_raw --once
ros2 topic hz /scan
ros2 topic echo /odometry/filtered --once
```

Match the example agent port to the actual ESP32. Verify that the odometry controller publishes raw `/odom` and that the EKF publishes `/odometry/filtered`. Assign exactly one publisher for the `odom → base_link` transform. If the EKF is that publisher, disable odometry TF in the drive controller.

## 5. Map, localize, and navigate

1. Start SLAM Toolbox with the robot odometry and chosen scan topic. Drive the complete route slowly with teleoperation and close a loop when possible. Check that the map covers start, goal, and all intended detours.
2. Save the occupancy map and stop mapping before starting AMCL with the saved map. In RViz, set the initial pose and confirm that the live scan aligns with the map. SLAM Toolbox supplies `map → odom` during mapping and AMCL supplies it during localization.
3. Start the Nav2 lifecycle nodes and verify the global and local costmaps. Configure the robot footprint, safety margins, kinematic limits, and sensor observation sources. The thesis documents NavFn with A* and DWB. Test a short clear route before adding turns and obstacles.

```bash
mkdir -p maps
ros2 run nav2_map_server map_saver_cli -f maps/kbtu_hallway
ros2 run tf2_ros tf2_echo map base_link
ros2 action list -t
```

If a goal produces a `worldToMap` error, inspect the goal, map bounds, and costmap coverage in RViz. Extend mapping coverage if the goal lies outside the saved map. The thesis documents this failure during hallway trials.

## 6. Validate the prototype

| Test | Evidence to record |
| --- | --- |
| Straight motion and turn in place | Commanded motion, wheel directions, measured distance and heading, and odometry error |
| Sensor alignment | LiDAR and camera projections aligned in RViz, stable timestamps, and a connected TF tree |
| Manual override and drive stop | Manual priority works, motion stops when input expires, and hardware emergency stop removes drive power |
| Navigation | Start and goal, map revision, path completion, interventions, and any planner errors |

Run the same clear-path, doorway, and loop scenarios in simulation and on the prototype before comparing results. The thesis reports **3/3** successful simulation scenarios and **2/3** real hallway runs. These are the project's reported results. [Thesis, chapters 4–5](thesis/thesis.pdf#page=59)
