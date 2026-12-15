"""Run the thesis motion checks without ROS or physical actuators."""

from .model import Robot


def main():
    print("Scenario            x (m)    y (m)   yaw (rad)")
    for name, linear, angular, steps in [
        ("Straight", 0.5, 0.0, 500),
        ("Turn in place", 0.0, 1.0, 314),
        ("Left arc", 0.3, 0.5, 150),
    ]:
        robot = Robot()
        for _ in range(steps):
            robot.step(linear, angular, 0.02)
        print(f"{name:<16} {robot.x:8.3f} {robot.y:8.3f} {robot.yaw:10.3f}")


if __name__ == "__main__":
    main()
