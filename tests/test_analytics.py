from orbit.analytics import build_analytics


def test_analytics_distributions_reconcile_to_catalog_totals() -> None:
    result = build_analytics()
    assert sum(result["risk_distribution"].values()) == result["events_total"]
    assert sum(result["data_quality_distribution"].values()) == result["events_total"]
    assert sum(result["object_type_distribution"].values()) == result["objects_total"]


def test_analytics_contains_bounded_score_statistics_and_synthetic_advisory() -> None:
    result = build_analytics()
    statistics = result["risk_score_statistics"]
    assert 0 <= statistics["minimum"] <= statistics["average"] <= statistics["maximum"] <= 100
    assert result["highest_scored_event_id"]
    assert "synthetic" in result["advisory"].lower()
