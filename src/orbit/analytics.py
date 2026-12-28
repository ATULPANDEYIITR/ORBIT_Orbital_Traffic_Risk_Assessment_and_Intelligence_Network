"""Deterministic catalog analytics derived from the in-memory synthetic dataset."""

from __future__ import annotations

from orbit.catalog import DEMO_EVENTS, OBJECTS
from orbit.models import DataQuality, ObjectType, RiskLevel


def build_analytics() -> dict:
    """Return reusable catalog distributions without implying live observations."""
    risk_distribution = {
        level.value: sum(event.risk.level == level for event in DEMO_EVENTS)
        for level in RiskLevel
    }
    quality_distribution = {
        quality.value: sum(event.data_quality == quality for event in DEMO_EVENTS)
        for quality in DataQuality
    }
    object_type_distribution = {
        object_type.value: sum(obj.object_type == object_type for obj in OBJECTS)
        for object_type in ObjectType
    }
    scores = [event.risk.score for event in DEMO_EVENTS]
    highest = max(DEMO_EVENTS, key=lambda event: event.risk.score, default=None)

    return {
        "data_mode": "SYNTHETIC DEMONSTRATION DATA",
        "events_total": len(DEMO_EVENTS),
        "objects_total": len(OBJECTS),
        "risk_distribution": risk_distribution,
        "data_quality_distribution": quality_distribution,
        "object_type_distribution": object_type_distribution,
        "risk_score_statistics": {
            "minimum": round(min(scores), 1) if scores else 0.0,
            "maximum": round(max(scores), 1) if scores else 0.0,
            "average": round(sum(scores) / len(scores), 1) if scores else 0.0,
        },
        "highest_scored_event_id": highest.event_id if highest else None,
        "advisory": (
            "Aggregations describe only the bundled synthetic catalog. "
            "They are not statistics about the tracked orbital environment."
        ),
    }
