"""Validated domain models used by the ORBIT service."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class RiskLevel(StrEnum):
    """Ordinal risk bands for the transparent demonstration score."""

    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ObjectType(StrEnum):
    PAYLOAD = "PAYLOAD"
    ROCKET_BODY = "ROCKET_BODY"
    DEBRIS = "DEBRIS"
    UNKNOWN = "UNKNOWN"


class DataQuality(StrEnum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class OrbitalObject(StrictModel):
    object_id: str = Field(min_length=1, max_length=32, pattern=r"^[A-Z0-9-]+$")
    name: str = Field(min_length=1, max_length=80)
    object_type: ObjectType
    altitude_km: float = Field(gt=0, le=100_000)
    inclination_deg: float = Field(ge=0, le=180)
    eccentricity: float = Field(ge=0, lt=1)
    status: str = Field(default="TRACKED", max_length=24)


class OrbitalMetrics(StrictModel):
    method: str
    altitude_km: float = Field(gt=0, le=100_000)
    semi_major_axis_km: float = Field(gt=0)
    orbital_period_minutes: float = Field(gt=0)
    mean_motion_revolutions_per_day: float = Field(gt=0)
    circular_speed_km_s: float = Field(gt=0)
    assumptions: list[str]
    advisory: str


class RiskAssessmentInput(StrictModel):
    """Inputs for the ORBIT heuristic; Pc is a probability in [0, 1]."""

    probability_of_collision: float = Field(ge=0, le=1)
    miss_distance_km: float = Field(ge=0, le=100_000)
    relative_velocity_km_s: float = Field(ge=0, le=100)
    time_to_tca_hours: float = Field(ge=0, le=24 * 365)


class RiskAssessment(StrictModel):
    score: float = Field(ge=0, le=100)
    level: RiskLevel
    probability_component: float
    geometry_component: float
    urgency_component: float
    explanation: list[str]
    model_version: str = "heuristic-v1"
    advisory: str = "Decision-support estimate only; validate with authoritative conjunction data."


class ConjunctionEvent(StrictModel):
    event_id: str
    primary_object_id: str
    secondary_object_id: str
    tca_utc: datetime
    probability_of_collision: float = Field(ge=0, le=1)
    miss_distance_km: float = Field(ge=0)
    relative_velocity_km_s: float = Field(ge=0)
    time_to_tca_hours: float = Field(ge=0)
    data_quality: DataQuality
    source: str = "SYNTHETIC_DEMO"
    risk: RiskAssessment


class SummaryResponse(StrictModel):
    events_total: int
    high_or_critical: int
    objects_monitored: int
    average_risk_score: float
    next_tca_utc: datetime
    data_mode: str = "SYNTHETIC DEMONSTRATION DATA"
