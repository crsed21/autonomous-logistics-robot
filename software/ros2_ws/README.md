# ROS 2 simulation quick start

The new `logistics_sim` package models the four wheels as a differential drive. It integrates integer wheel RPM at 50 Hz and publishes a simplified robot model. The wheel radius and track follow the thesis. Body and axle placement are illustrative. The model assumes ideal traction and has no physical device access, obstacle sensing or path planning.

## Build

Use a Linux environment with ROS 2 Jazzy Desktop, colcon and initialized rosdep. From the repository root, run

```bash
source /opt/ros/jazzy/setup.bash
cd software/ros2_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install --packages-select logistics_sim
source install/setup.bash
ros2 launch logistics_sim demo.launch.py
```

## Drive the simulated robot

In another terminal, source ROS and publish a velocity command. Press Ctrl+C to stop the publisher. The model clears a stale command after 0.5 seconds.

```bash
source /opt/ros/jazzy/setup.bash
ros2 topic pub -r 10 /sim/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.3}, angular: {z: 0.5}}"
```

In a third ROS terminal, run `ros2 topic echo /sim/odom --once` and `ros2 topic echo /sim/joint_states --once`. In RViz2 set **Fixed Frame** to `sim_odom`, add **RobotModel** using `/robot_description`, and add **Odometry** on `/sim/odom`. The robot should trace a left arc and hold its final pose when commands expire.

## Scope

The [historical launch files](../recovered/launch/) are outside this workspace. The [implementation guide](../../docs/implementation-guide.md) describes the additional assets and hardware checks for the original platform.
