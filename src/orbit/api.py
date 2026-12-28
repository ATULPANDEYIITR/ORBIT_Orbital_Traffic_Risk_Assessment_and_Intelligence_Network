"""FastAPI application and static dashboard hosting."""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from orbit import __version__
from orbit.analytics import build_analytics
from orbit.catalog import CATALOG_GENERATED_AT, DEMO_EVENTS, OBJECTS
from orbit.middleware import RequestContextMiddleware, RequestSizeLimitMiddleware
from orbit.models import (
    DataQuality,
    RiskAssessment,
    RiskAssessmentInput,
    RiskLevel,
    SummaryResponse,
)
from orbit.orbital import estimate_circular_orbit
from orbit.scoring import calculate_risk
from orbit.service import get_event, get_object, list_events, summary

WEB_DIR = Path(__file__).resolve().parent / "web"
MAX_BODY_BYTES = 16_384

app = FastAPI(
    title="ORBIT | Orbital Traffic Risk Intelligence",
    description=(
        "A local decision-support prototype for exploring orbital conjunction risk. "
        "The included catalog is synthetic and is not a live space-surveillance feed."
    ),
    version=__version__,
    docs_url="/docs",
    redoc_url=None,
)


@app.get("/", include_in_schema=False)
async def dashboard():
    return FileResponse(WEB_DIR / "index.html")


app.mount("/assets", StaticFiles(directory=WEB_DIR), name="assets")


@app.get("/api/v1/health", tags=["system"])
async def health() -> dict:
    """Liveness probe: the API process can answer requests."""
    return {"status": "ok", "service": "ORBIT", "version": __version__, "data_mode": "synthetic"}


@app.get("/api/v1/health/ready", tags=["system"])
async def readiness() -> dict:
    """Readiness probe: the in-memory demonstration catalog is initialized."""
    if not OBJECTS or not DEMO_EVENTS:
        raise HTTPException(status_code=503, detail="Catalog is not ready.")
    return {
        "status": "ready",
        "objects_available": len(OBJECTS),
        "events_available": len(DEMO_EVENTS),
        "data_mode": "synthetic",
    }


@app.get("/api/v1/summary", response_model=SummaryResponse, tags=["catalog"])
async def get_summary() -> dict:
    return summary()


@app.get("/api/v1/analytics", tags=["analytics"])
async def get_analytics() -> dict:
    return build_analytics()


@app.get("/api/v1/provenance", tags=["governance"])
async def get_provenance() -> dict:
    return {
        "data_mode": "SYNTHETIC DEMONSTRATION DATA",
        "source": "Bundled scenario definitions in src/orbit/catalog.py",
        "generated_at_utc": CATALOG_GENERATED_AT.isoformat(),
        "generation_policy": (
            "Event scenarios are instantiated in memory at application-process startup; "
            "TCA timestamps are relative to that process start."
        ),
        "risk_model": "heuristic-v1",
        "external_data_connections": [],
        "operational_limitations": [
            "No authoritative space-surveillance feed is connected.",
            "No orbit propagation, covariance processing, or validated collision probability is computed.",
            "Risk scores and event values are synthetic and non-operational.",
        ],
    }


@app.get("/api/v1/objects", tags=["catalog"])
async def get_objects() -> list[dict]:
    return [obj.model_dump(mode="json") for obj in OBJECTS]


@app.get("/api/v1/objects/{object_id}", tags=["catalog"])
async def get_object_detail(object_id: str) -> dict:
    orbital_object = get_object(object_id)
    if orbital_object is None:
        raise HTTPException(status_code=404, detail="Orbital object not found.")
    metrics = estimate_circular_orbit(orbital_object.altitude_km)
    return {
        "object": orbital_object.model_dump(mode="json"),
        "orbital_metrics": metrics.model_dump(mode="json"),
        "metric_scope": "ESTIMATE_ONLY",
    }


@app.get("/api/v1/conjunctions", tags=["catalog"])
async def get_conjunctions(
    risk: RiskLevel | None = Query(default=None, description="Optional risk band filter."),
    q: str | None = Query(default=None, max_length=80, description="Search event or object identifiers."),
    object_id: str | None = Query(default=None, max_length=32, description="Match either event object identifier."),
    data_quality: DataQuality | None = Query(default=None, description="Optional data-quality filter."),
    page: int = Query(default=1, ge=1, le=10_000),
    page_size: int = Query(default=20, ge=1, le=100),
) -> dict:
    events = list_events(risk=risk, query=q, object_id=object_id, data_quality=data_quality)
    start = (page - 1) * page_size
    items = events[start : start + page_size]
    return {
        "items": [event.model_dump(mode="json") for event in items],
        "count": len(events),
        "page": page,
        "page_size": page_size,
    }


@app.get("/api/v1/conjunctions/{event_id}", tags=["catalog"])
async def get_conjunction(event_id: str) -> dict:
    event = get_event(event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Conjunction event not found.")
    return event.model_dump(mode="json")


@app.post("/api/v1/risk/score", response_model=RiskAssessment, tags=["analysis"])
async def score_risk(payload: RiskAssessmentInput) -> RiskAssessment:
    return calculate_risk(payload)


@app.get("/api/v1/config", tags=["system"])
async def public_config() -> dict:
    return {
        "service_name": "ORBIT",
        "version": __version__,
        "risk_model": "heuristic-v1",
        "data_mode": "synthetic",
    }


app.add_middleware(RequestSizeLimitMiddleware, max_body_bytes=MAX_BODY_BYTES)
app.add_middleware(RequestContextMiddleware)

if os.getenv("ORBIT_ALLOWED_HOSTS"):
    from fastapi.middleware.trustedhost import TrustedHostMiddleware

    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=[
            host.strip()
            for host in os.environ["ORBIT_ALLOWED_HOSTS"].split(",")
            if host.strip()
        ],
    )
