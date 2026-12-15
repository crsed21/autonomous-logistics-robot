# Autonomous Logistics Robot

A four-wheel differential-drive prototype for indoor deliveries, developed as a 2026 robotics and mechatronics capstone at Kazakh-British Technical University.

![Isometric CAD render of the delivery robot](media/renders/robot-isometric.png)

[Implementation guide](docs/implementation-guide.md) · [Source listings](software/) · [Robot assembly drawing](hardware/drawings/robot-assembly.pdf) · [Thesis PDF](docs/thesis/thesis.pdf)

## Run the simulation

With Python 3.10 or newer, run these commands from the repository root. The standalone demo uses only the Python standard library.

```bash
cd software/ros2_ws/src/logistics_sim
python -m logistics_sim.demo
python -m unittest discover -s test -v
```

The reconstructed model simulates straight motion, a turn in place and a left arc. Its 10-second straight run covers 4.974 m after rounding wheel speed toward zero to 95 RPM. See the [ROS 2 quick start](software/ros2_ws/README.md) for live commands and RViz visualization.

## Prototype

- **Drive:** four DDSM115 hub motors controlled over RS-485
- **Sensors:** D500 2D LiDAR, two Intel RealSense D435i cameras, and an MPU-9250/6500 IMU connected to an ESP32
- **Autonomy:** ROS 2, SLAM Toolbox for mapping, AMCL for localization, and Nav2 for navigation
- **Simulation:** Gazebo Classic and RViz2 were used to test the navigation stack before hallway trials

Chapters 4–5 of the [thesis](docs/thesis/thesis.pdf) report **3 of 3** successful simulation scenarios and **2 of 3** successful physical trials. The [engineering review](docs/project-review.md) documents conflicting accounts of the trial conditions and outstanding electrical checks. The Python demo tests kinematics only.

## Repository contents

| Folder | Contents |
| --- | --- |
| [`hardware/cad/`](hardware/cad/) | Editable AutoCAD DWG files |
| [`hardware/drawings/`](hardware/drawings/) | PDF drawings for assembly, wiring, kinematics, and parts |
| [`hardware/3d-printing/`](hardware/3d-printing/) | STL and 3MF files for camera mounts and frame parts |
| [`docs/thesis/`](docs/thesis/) | Final report and editable manuscript |
| [`docs/presentation/`](docs/presentation/) | [Defense slides](docs/presentation/defense-slides.pptx) |
| [`software/`](software/) | ROS 2 simulation package, recovered launch files and DDSM driver, example parameters |
| [`media/`](media/) | Selected [renders](media/renders/) and [videos](media/video/) |

The [software inventory](software/) identifies the files recovered from the thesis and the additional assets needed to build the complete ROS 2 workspace.

The slides and videos use Git LFS. With Git LFS installed, run `git lfs pull` after cloning to download them.

**Authors:** Ainur Azamatkyzy, Dosymzhan Birzhanuly, and Galymzhan Kaliakparov
