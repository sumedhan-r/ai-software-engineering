"""Run the app with telemetry set up, the same way it runs in production."""

from collections.abc import Iterator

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
    assert "x-correlation-id" in response.headers


def test_greeting_in_other_language(client: TestClient) -> None:
    assert client.get("/greetings/Ada?language=es").json() == {"message": "¡Hola, Ada!"}


def test_greeting_unknown_language_is_404(client: TestClient) -> None:
    assert client.get("/greetings/Ada?language=xx").status_code == 404


def test_demo_endpoint(client: TestClient) -> None:
    assert client.get("/demo/simple").status_code == 200
