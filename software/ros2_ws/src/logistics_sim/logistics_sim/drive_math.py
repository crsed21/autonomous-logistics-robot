"""Differential-drive calculations based on thesis sections 3.1 and 4.2."""

import math


def wheel_rpm(
    linear_mps: float,
    angular_rad_s: float,
    *,
    wheel_radius_m: float = 0.05,
    wheel_separation_m: float = 0.30,
    rpm_limit: int = 330,
) -> tuple[int, int]:
    """Return left and right wheel RPM before applying individual motor directions."""
    if not all(math.isfinite(value) for value in (
        linear_mps, angular_rad_s, wheel_radius_m, wheel_separation_m
    )):
        raise ValueError("Drive command and geometry must be finite")
    if wheel_radius_m <= 0 or wheel_separation_m <= 0 or rpm_limit <= 0:
        raise ValueError("Drive geometry and RPM limit must be positive")

    turn_mps = angular_rad_s * wheel_separation_m / 2.0
    rpm_per_mps = 60.0 / (math.tau * wheel_radius_m)
    left_rpm = (linear_mps - turn_mps) * rpm_per_mps
    right_rpm = (linear_mps + turn_mps) * rpm_per_mps
    return (
        int(max(-rpm_limit, min(rpm_limit, left_rpm))),
        int(max(-rpm_limit, min(rpm_limit, right_rpm))),
    )


def crc8_maxim(data: bytes) -> int:
    """Return the CRC-8/MAXIM check byte for the input bytes."""
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0x8C if crc & 1 else 0)
    return crc
