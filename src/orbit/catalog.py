"""Small, explicitly synthetic catalog for local demonstrations."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from orbit.models import (
    ConjunctionEvent,
    DataQuality,
    ObjectType,
    OrbitalObject,
    RiskAssessmentInput,
)
from orbit.scoring import calculate_risk

OBJECTS: tuple[OrbitalObject, ...] = (
    OrbitalObject(object_id="OR-1001", name="Asteria-1", object_type=ObjectType.PAYLOAD, altitude_km=548, inclination_deg=53.2, eccentricity=0.0011),
    OrbitalObject(object_id="OR-1002", name="Asteria-2", object_type=ObjectType.PAYLOAD, altitude_km=551, inclination_deg=53.1, eccentricity=0.0014),
    OrbitalObject(object_id="OR-2044", name="Launch Vehicle Body 2044", object_type=ObjectType.ROCKET_BODY, altitude_km=562, inclination_deg=53.4, eccentricity=0.0022),
    OrbitalObject(object_id="OR-3308", name="Tracked Fragment 3308", object_type=ObjectType.DEBRIS, altitude_km=563, inclination_deg=53.6, eccentricity=0.0028),
    OrbitalObject(object_id="OR-4402", name="Helios Pathfinder", object_type=ObjectType.PAYLOAD, altitude_km=720, inclination_deg=98.1, eccentricity=0.0008),
    OrbitalObject(object_id="OR-5520", name="Catalog Object 5520", object_type=ObjectType.UNKNOWN, altitude_km=721, inclination_deg=98.0, eccentricity=0.0012),
    OrbitalObject(object_id="OR-6812", name="Upper Stage 6812", object_type=ObjectType.ROCKET_BODY, altitude_km=820, inclination_deg=98.6, eccentricity=0.0031),
)


def build_demo_events(now: datetime | None = None) -> tuple[ConjunctionEvent, ...]:
    """Build repeatable synthetic event scenarios relative to a UTC reference."""
    reference = now or datetime.now(UTC)
    scenarios = (
        ("EVT-OR-001", "OR-1001", "OR-2044", 4.0e-4, 0.62, 14.8, 2.5, DataQuality.HIGH),
        ("EVT-OR-002", "OR-1002", "OR-3308", 2.5e-5, 1.8, 12.4, 8.0, DataQuality.MEDIUM),
        ("EVT-OR-003", "OR-4402", "OR-5520", 8.0e-7, 4.2, 9.1, 21.0, DataQuality.HIGH),
        ("EVT-OR-004", "OR-6812", "OR-5520", 1.2e-6, 7.5, 10.2, 38.0, DataQuality.LOW),
        ("EVT-OR-005", "OR-1001", "OR-3308", 7.0e-8, 12.0, 13.0, 55.0, DataQuality.MEDIUM),
        ("EVT-OR-006", "OR-4402", "OR-6812", 3.0e-9, 24.0, 7.2, 70.0, DataQuality.HIGH),
    )
    events: list[ConjunctionEvent] = []
    for event_id, primary, secondary, pc, miss, velocity, hours, quality in scenarios:
        assessment = calculate_risk(
            RiskAssessmentInput(
                probability_of_collision=pc,
                miss_distance_km=miss,
                relative_velocity_km_s=velocity,
                time_to_tca_hours=hours,
            )
        )
        events.append(
            ConjunctionEvent(
                event_id=event_id,
                primary_object_id=primary,
                secondary_object_id=secondary,
                tca_utc=reference + timedelta(hours=hours),
                probability_of_collision=pc,
                miss_distance_km=miss,
                relative_velocity_km_s=velocity,
                time_to_tca_hours=hours,
                data_quality=quality,
                risk=assessment,
            )
        )
    return tuple(events)


CATALOG_GENERATED_AT = datetime.now(UTC)
DEMO_EVENTS = build_demo_events(CATALOG_GENERATED_AT)
