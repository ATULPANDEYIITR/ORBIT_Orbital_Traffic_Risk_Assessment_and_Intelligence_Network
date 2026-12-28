from fastapi.testclient import TestClient

from orbit.api import app

client = TestClient(app)


def test_health_and_security_headers() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["x-request-id"]


def test_readiness_reports_initialized_synthetic_catalog() -> None:
    response = client.get("/api/v1/health/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"
    assert response.json()["objects_available"] > 0
    assert response.json()["events_available"] > 0


def test_dashboard_is_served() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "ORBIT" in response.text


def test_summary_and_catalog() -> None:
    summary = client.get("/api/v1/summary")
    events = client.get("/api/v1/conjunctions")
    objects = client.get("/api/v1/objects")
    assert summary.status_code == events.status_code == objects.status_code == 200
    assert summary.json()["events_total"] == len(events.json()["items"])
    assert len(objects.json()) >= 1


def test_event_filters_and_pagination() -> None:
    response = client.get("/api/v1/conjunctions", params={"risk": "HIGH", "page": 1, "page_size": 1})
    assert response.status_code == 200
    assert response.json()["page_size"] == 1
    assert all(item["risk"]["level"] == "HIGH" for item in response.json()["items"])


def test_unknown_event_returns_404() -> None:
    assert client.get("/api/v1/conjunctions/NOT-REAL").status_code == 404


def test_risk_endpoint_and_validation() -> None:
    payload = {
        "probability_of_collision": 1e-4,
        "miss_distance_km": 0.8,
        "relative_velocity_km_s": 12.5,
        "time_to_tca_hours": 4,
    }
    response = client.post("/api/v1/risk/score", json=payload)
    assert response.status_code == 200
    assert 0 <= response.json()["score"] <= 100
    invalid = {**payload, "probability_of_collision": 2}
    assert client.post("/api/v1/risk/score", json=invalid).status_code == 422


def test_oversized_request_rejected() -> None:
    response = client.post(
        "/api/v1/risk/score",
        content=b" " * 16_385,
        headers={"content-length": "16385", "content-type": "application/json"},
    )
    assert response.status_code == 413
    assert response.headers["x-request-id"]


def test_static_assets_are_served_without_external_resources() -> None:
    css = client.get("/assets/app.css")
    script = client.get("/assets/app.js")
    assert css.status_code == script.status_code == 200
    assert "https://fonts.googleapis.com" not in css.text


def test_pagination_bounds_are_enforced() -> None:
    assert client.get("/api/v1/conjunctions", params={"page_size": 101}).status_code == 422
