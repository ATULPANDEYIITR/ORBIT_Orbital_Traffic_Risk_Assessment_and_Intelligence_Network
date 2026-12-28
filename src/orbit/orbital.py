"""Transparent circular two-body orbital metric estimates for demonstration use."""

from __future__ import annotations

import math

from orbit.models import OrbitalMetrics

EARTH_MEAN_RADIUS_KM = 6_371.0088
EARTH_GRAVITATIONAL_PARAMETER_KM3_S2 = 398_600.4418
METRIC_METHOD = "circular-two-body-estimate"


def estimate_circular_orbit(altitude_km: float) -> OrbitalMetrics:
    """Estimate period, mean motion, and circular speed from altitude alone.

    This is a pedagogical two-body approximation. It is not an orbit propagator,
    state estimator, conjunction screening algorithm, or operational ephemeris.
    """
    if not math.isfinite(altitude_km) or not 0 < altitude_km <= 100_000:
        raise ValueError("altitude_km must be finite and within (0, 100000].")

    semi_major_axis_km = EARTH_MEAN_RADIUS_KM + altitude_km
    mu = EARTH_GRAVITATIONAL_PARAMETER_KM3_S2
    period_seconds = 2 * math.pi * math.sqrt(semi_major_axis_km**3 / mu)
    circular_speed_km_s = math.sqrt(mu / semi_major_axis_km)
    period_minutes = period_seconds / 60

    return OrbitalMetrics(
        method=METRIC_METHOD,
        altitude_km=round(altitude_km, 3),
        semi_major_axis_km=round(semi_major_axis_km, 3),
        orbital_period_minutes=round(period_minutes, 3),
        mean_motion_revolutions_per_day=round(86_400 / period_seconds, 5),
        circular_speed_km_s=round(circular_speed_km_s, 5),
        assumptions=[
            "Spherical Earth represented by its mean radius.",
            "Point-mass two-body gravity using the stated Earth gravitational parameter.",
            "Circular orbit with altitude interpreted above mean Earth radius.",
            "No eccentricity, inclination, perturbations, drag, covariance, or state propagation.",
        ],
        advisory="Estimate only. Do not use for conjunction response or flight-safety decisions.",
    )
