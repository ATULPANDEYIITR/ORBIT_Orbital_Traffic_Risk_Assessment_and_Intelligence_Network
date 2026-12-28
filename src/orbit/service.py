"""Read-only catalog query and summary services."""

from __future__ import annotations

from orbit.catalog import DEMO_EVENTS, OBJECTS
from orbit.models import ConjunctionEvent, DataQuality, RiskLevel


def list_events(
    *,
    risk: RiskLevel | None = None,
    query: str | None = None,
    object_id: str | None = None,
    data_quality: DataQuality | None = None,
) -> list[ConjunctionEvent]:
    events = list(DEMO_EVENTS)
    if risk is not None:
        events = [event for event in events if event.risk.level == risk]
    if data_quality is not None:
        events = [event for event in events if event.data_quality == data_quality]
    if object_id:
        object_key = object_id.casefold()
        events = [
            event
            for event in events
            if object_key in {event.primary_object_id.casefold(), event.secondary_object_id.casefold()}
        ]
    if query:
        needle = query.casefold()
        events = [
            event
            for event in events
            if needle in event.event_id.casefold()
            or needle in event.primary_object_id.casefold()
            or needle in event.secondary_object_id.casefold()
        ]
    return sorted(events, key=lambda event: (-event.risk.score, event.tca_utc))


def get_event(event_id: str) -> ConjunctionEvent | None:
    return next((event for event in DEMO_EVENTS if event.event_id == event_id), None)


def get_object(object_id: str):
    key = object_id.casefold()
    return next((obj for obj in OBJECTS if obj.object_id.casefold() == key), None)


def summary() -> dict:
    scores = [event.risk.score for event in DEMO_EVENTS]
    high_count = sum(event.risk.level in {RiskLevel.HIGH, RiskLevel.CRITICAL} for event in DEMO_EVENTS)
    return {
        "events_total": len(DEMO_EVENTS),
        "high_or_critical": high_count,
        "objects_monitored": len(OBJECTS),
        "average_risk_score": round(sum(scores) / len(scores), 1) if scores else 0.0,
        "next_tca_utc": min(event.tca_utc for event in DEMO_EVENTS),
        "data_mode": "SYNTHETIC DEMONSTRATION DATA",
    }
