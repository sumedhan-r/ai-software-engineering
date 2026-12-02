"""Unit test for greetings business logic. @instrument needs a tracer, so use a no-op one."""

import pytest
from opentelemetry.trace import NoOpTracer

from app.greetings.service import build_greeting


@pytest.fixture(autouse=True)
def noop_tracer(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("app.core.telemetry.tracing._tracer", NoOpTracer())


async def test_build_greeting() -> None:
    assert await build_greeting("Ada") == "Hello, Ada!"
