# System architecture

The prototype uses four hub motors as two sides of a differential drive. The ROS 2 stack combines wheel feedback and an IMU for odometry, builds a map from range observations, and navigates to goals on a saved map.

```mermaid
flowchart TD
    lidar["D500 LiDAR"] --> scans["2D scan processing"]
    cameras["RealSense depth cameras"] --> scans
    scans --> slam["SLAM Toolbox"]
    scans --> amcl["AMCL"]
    slam --> map["Saved occupancy map"]
    map --> amcl
    imu["ESP32 IMU via micro-ROS"] --> ekf["EKF odometry"]
    wheels["DDSM115 wheel feedback"] --> ekf
    amcl --> nav["Nav2"]
    ekf --> nav
    nav --> mux["Velocity arbitration"]
    manual["Joystick or keyboard"] --> mux
    mux --> drive["Motor control over RS-485"]
```

| Subsystem | Documented implementation |
| --- | --- |
| Motor control | The drive layer converts linear and angular commands to wheel speeds. The DDSM115 interface sends commands and reads feedback over RS-485 |
| Odometry | The `robot_localization` EKF combines wheel odometry and IMU measurements. The ESP32 publishes IMU data through micro-ROS |
| Mapping and localization | SLAM Toolbox builds the 2D map. AMCL estimates pose against the saved map for navigation |
| Navigation and manual control | Nav2 plans and follows paths. `twist_mux` gives joystick and keyboard commands priority |
| Simulation | Gazebo Classic uses the chassis model and a simulated drive interface. RViz2 displays the map and robot state |

## Source files referenced by the thesis

| Artifact | Purpose |
| --- | --- |
| `chassis_description`, `launch_robot_imu.launch.py` | Robot bring-up |
| `chassis.xacro`, `ros2_control.xacro`, `test.world` | Robot model, control description, and simulation environment |
| `ddsm_node.py`, `ddsm_hardware_interface.cpp` | Drive and feedback examples shown in the thesis |
| `ekf.yaml`, `nav2_params.yaml` | Sensor fusion and navigation parameters |
| ESP32 micro-ROS firmware | IMU acquisition and publishing |

This overview follows chapters 2–5 of the [thesis](thesis/thesis.pdf). The [software inventory](../software/) links the recovered launch and C++ driver listings. The thesis also describes a Python drive node. The full configuration and ESP32 firmware are still needed to reproduce the robot's deployment.
