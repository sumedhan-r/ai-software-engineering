"""Unit test for business logic. @instrument needs telemetry set up, so use a no-op tracer."""

import pytest
from opentelemetry.trace import NoOpTracer

from app.greetings import service as greeting


@pytest.fixture(autouse=True)
def noop_tracer(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("shared.telemetry.tracing._tracer", NoOpTracer())


async def test_build_greeting() -> None:
    assert await greeting.build_greeting("Ada") == "Hello, Ada!"
