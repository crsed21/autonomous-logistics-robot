"""Exact planar integration of piecewise-constant wheel velocities."""

from dataclasses import dataclass
import math

from .drive_math import wheel_rpm


@dataclass
class Robot:
    x: float = 0.0
    y: float = 0.0
    yaw: float = 0.0
    left_angle: float = 0.0
    right_angle: float = 0.0

    radius = 0.05
    track = 0.30

    def step(self, linear, angular, dt):
        if not math.isfinite(dt) or dt < 0:
            raise ValueError("Time step must be finite and nonnegative")
        left, right = wheel_rpm(linear, angular, wheel_radius_m=self.radius,
                                wheel_separation_m=self.track)
        left_rate = left * math.tau / 60
        right_rate = right * math.tau / 60
        speed = self.radius * (right_rate + left_rate) / 2
        yaw_rate = self.radius * (right_rate - left_rate) / self.track
        half_turn = yaw_rate * dt / 2
        distance = speed * dt
        if half_turn:
            distance *= math.sin(half_turn) / half_turn
        self.x += distance * math.cos(self.yaw + half_turn)
        self.y += distance * math.sin(self.yaw + half_turn)
        self.yaw = math.remainder(self.yaw + 2 * half_turn, math.tau)
        self.left_angle += left_rate * dt
        self.right_angle += right_rate * dt
        return speed, yaw_rate
