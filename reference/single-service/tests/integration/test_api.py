"""Run the app with telemetry set up, the same way it runs in production."""

import json
import logging
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:  # runs lifespan: telemetry setup + shutdown
        yield test_client


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "healthy"}


def test_greeting(client: TestClient) -> None:
    response = client.get("/greetings/Ada")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello, Ada!"}


def test_greeting_in_other_language(client: TestClient) -> None:
    assert client.get("/greetings/Ada?language=es").json() == {"message": "¡Hola, Ada!"}


def test_greeting_unknown_language_is_404(client: TestClient) -> None:
    assert client.get("/greetings/Ada?language=xx").status_code == 404


def test_demo_endpoint(client: TestClient) -> None:
    assert client.get("/demo/simple").status_code == 200


def _request_events(caplog: pytest.LogCaptureFixture) -> list[dict[str, Any]]:
    events = []
    for record in caplog.records:
        try:
            event = json.loads(record.getMessage())
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("message") == "request":
            events.append(event)
    return events


def test_request_event_uses_catalog_names(client: TestClient, caplog: pytest.LogCaptureFixture) -> None:
    """One wide event per request, named as in docs/principles/observability/instrumentation/attributes.md."""
    with caplog.at_level(logging.INFO):
        client.get("/greetings/Ada")

    [event] = _request_events(caplog)
    assert event["feature"] == "greetings"
    assert event["http.route"] == "/greetings/{name}"
    assert event["http.request.method"] == "GET"
    assert event["http.response.status_code"] == 200
    assert event["outcome"] == "success"
    for key in ("work.duration_ms", "trace.id", "service.name", "service.environment"):
        assert key in event, key
