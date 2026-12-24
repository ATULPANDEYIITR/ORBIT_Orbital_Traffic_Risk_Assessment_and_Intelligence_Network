"""Transparent, deterministic heuristic scoring for demonstration and triage."""

from __future__ import annotations

import math

from orbit.models import RiskAssessment, RiskAssessmentInput, RiskLevel

MODEL_VERSION = "heuristic-v1"


def _clamp(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, value))


def calculate_risk(inputs: RiskAssessmentInput) -> RiskAssessment:
    """Return a 0-100 triage score, not a physical collision probability.

    The score combines a logarithmic transformation of Pc (60%), a miss-distance
    proximity term (25%), and time-to-TCA urgency (15%). Relative velocity is
    reported in the input but deliberately not weighted until a validated
    mission-specific calibration exists.
    """
    pc = inputs.probability_of_collision
    if pc <= 0:
        probability_component = 0.0
    else:
        probability_component = 60.0 * _clamp((math.log10(pc) + 9.0) / 7.0)

    geometry_component = 25.0 * (1.0 - _clamp(inputs.miss_distance_km / 10.0))
    urgency_component = 15.0 * (1.0 - _clamp(inputs.time_to_tca_hours / 72.0))
    total = _clamp((probability_component + geometry_component + urgency_component) / 100.0)
    score = round(total * 100.0, 1)

    if score >= 85:
        level = RiskLevel.CRITICAL
    elif score >= 65:
        level = RiskLevel.HIGH
    elif score >= 40:
        level = RiskLevel.MODERATE
    else:
        level = RiskLevel.LOW

    explanation = [
        f"Collision-probability contribution: {probability_component:.1f}/60.",
        f"Miss-distance contribution: {geometry_component:.1f}/25.",
        f"Time-to-TCA contribution: {urgency_component:.1f}/15.",
    ]
    if inputs.relative_velocity_km_s > 0:
        explanation.append(
            "Relative velocity is retained as context and is not weighted by heuristic-v1."
        )
    return RiskAssessment(
        score=score,
        level=level,
        probability_component=round(probability_component, 1),
        geometry_component=round(geometry_component, 1),
        urgency_component=round(urgency_component, 1),
        explanation=explanation,
        model_version=MODEL_VERSION,
    )
