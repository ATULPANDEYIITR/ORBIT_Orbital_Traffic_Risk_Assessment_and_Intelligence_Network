"""Read-only catalog query and summary services."""

from __future__ import annotations

from orbit.catalog import DEMO_EVENTS, OBJECTS
from orbit.models import RiskLevel


def list_events(*, risk: RiskLevel | None = None, query: str | None = None) -> list:
    events = list(DEMO_EVENTS)
    if risk is not None:
        events = [event for event in events if event.risk.level == risk]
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


def get_event(event_id: str):
    return next((event for event in DEMO_EVENTS if event.event_id == event_id), None)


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
