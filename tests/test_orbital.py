from __future__ import annotations

import math

import pytest

from orbit.orbital import (
    EARTH_GRAVITATIONAL_PARAMETER_KM3_S2,
    EARTH_MEAN_RADIUS_KM,
    estimate_circular_orbit,
)


def test_low_earth_orbit_estimate_has_expected_physical_scale() -> None:
    metrics = estimate_circular_orbit(400.0)
    assert metrics.semi_major_axis_km == round(EARTH_MEAN_RADIUS_KM + 400.0, 3)
    assert 90 < metrics.orbital_period_minutes < 95
    assert 15 < metrics.mean_motion_revolutions_per_day < 16
    assert 7 < metrics.circular_speed_km_s < 8
    assert metrics.method == "circular-two-body-estimate"


def test_circular_orbit_period_is_consistent_with_kepler_equation() -> None:
    metrics = estimate_circular_orbit(550.0)
    radius = metrics.semi_major_axis_km
    expected_seconds = 2 * math.pi * math.sqrt(
        radius**3 / EARTH_GRAVITATIONAL_PARAMETER_KM3_S2
    )
    assert metrics.orbital_period_minutes == round(expected_seconds / 60, 3)


@pytest.mark.parametrize("altitude", [0, -1, 100_001, float("inf"), float("nan")])
def test_invalid_altitude_is_rejected(altitude: float) -> None:
    with pytest.raises(ValueError):
        estimate_circular_orbit(altitude)
