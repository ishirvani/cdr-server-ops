from fastapi.testclient import TestClient
from prometheus_client.parser import (
    text_string_to_metric_families,
)

from api.main import app

client = TestClient(app)


def snapshot():
    response = client.get("/metrics")
    assert response.status_code == 200

    return {
        (s.name, tuple(sorted(s.labels.items()))): s.value
        for family in text_string_to_metric_families(
            response.text
        )
        for s in family.samples
    }


def value(data, name, **labels):
    return data.get(
        (name, tuple(sorted(labels.items()))),
        0,
    )


def test_request_counter():
    before = snapshot()

    for _ in range(5):
        assert client.get("/health").status_code == 200

    after = snapshot()

    labels = {
        "method": "GET",
        "route": "/health",
        "status": "200",
    }

    name = "cdr_api_requests_total"

    assert (
        value(after, name, **labels)
        - value(before, name, **labels)
    ) == 5


def test_latency_histogram():
    before = snapshot()

    assert client.get("/health").status_code == 200

    after = snapshot()

    labels = {
        "method": "GET",
        "route": "/health",
    }

    name = "cdr_api_request_duration_seconds_count"

    assert (
        value(after, name, **labels)
        - value(before, name, **labels)
    ) == 1


def test_in_progress_returns_to_zero():
    assert client.get("/health").status_code == 200

    assert value(
        snapshot(),
        "cdr_api_requests_in_progress",
    ) == 0


def test_metrics_does_not_count_itself():
    before = snapshot()
    after = snapshot()

    assert before == after


def test_unknown_route():
    before = snapshot()

    assert client.get(
        "/nonexistent-audit-route"
    ).status_code == 404

    after = snapshot()

    labels = {
        "method": "GET",
        "route": "unmatched",
        "status": "404",
    }

    name = "cdr_api_requests_total"

    assert (
        value(after, name, **labels)
        - value(before, name, **labels)
    ) == 1
