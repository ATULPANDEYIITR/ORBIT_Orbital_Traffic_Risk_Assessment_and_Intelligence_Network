from __future__ import annotations

import pytest
from pydantic import ValidationError

from orbit.models import RiskAssessmentInput, RiskLevel
from orbit.scoring import calculate_risk


def test_risk_score_is_bounded_and_repeatable() -> None:
    payload = RiskAssessmentInput(
        probability_of_collision=1e-4,
        miss_distance_km=0.5,
        relative_velocity_km_s=12.0,
        time_to_tca_hours=2.0,
    )
    first = calculate_risk(payload)
    assert first == calculate_risk(payload)
    assert 0 <= first.score <= 100
    assert first.level in RiskLevel


def test_risk_score_increases_with_probability_and_proximity() -> None:
    baseline = RiskAssessmentInput(
        probability_of_collision=1e-9,
        miss_distance_km=30,
        relative_velocity_km_s=10,
        time_to_tca_hours=72,
    )
    elevated = RiskAssessmentInput(
        probability_of_collision=1e-4,
        miss_distance_km=1,
        relative_velocity_km_s=10,
        time_to_tca_hours=72,
    )
    assert calculate_risk(elevated).score > calculate_risk(baseline).score


def test_very_low_probability_and_distant_approach_is_low_risk() -> None:
    payload = RiskAssessmentInput(
        probability_of_collision=0,
        miss_distance_km=100,
        relative_velocity_km_s=0,
        time_to_tca_hours=1000,
    )
    assessment = calculate_risk(payload)
    assert assessment.level == RiskLevel.LOW
    assert assessment.score == 0


@pytest.mark.parametrize(
    "field,value",
    [
        ("probability_of_collision", -0.1),
        ("probability_of_collision", 1.1),
        ("miss_distance_km", -1),
        ("relative_velocity_km_s", 101),
        ("time_to_tca_hours", 9000),
    ],
)
def test_invalid_inputs_are_rejected(field: str, value: float) -> None:
    data = {
        "probability_of_collision": 1e-5,
        "miss_distance_km": 2.0,
        "relative_velocity_km_s": 10.0,
        "time_to_tca_hours": 8.0,
    }
    data[field] = value
    with pytest.raises(ValidationError):
        RiskAssessmentInput(**data)


def test_unknown_input_fields_are_rejected() -> None:
    with pytest.raises(ValidationError):
        RiskAssessmentInput(
            probability_of_collision=1e-5,
            miss_distance_km=2,
            relative_velocity_km_s=10,
            time_to_tca_hours=8,
            hidden_override=True,
        )
