"""Unit tests for greetings business logic, with the repository swapped for a test double."""

import pytest
from opentelemetry.trace import NoOpTracer

from app.greetings.repository import InMemoryGreetingRepository
from app.greetings.service import UnsupportedLanguageError, build_greeting


@pytest.fixture(autouse=True)
def noop_tracer(monkeypatch: pytest.MonkeyPatch) -> None:
    # @instrument needs a tracer; a no-op one avoids setting up telemetry
    monkeypatch.setattr("app.core.telemetry.tracing._tracer", NoOpTracer())


async def test_build_greeting_uses_repository_template() -> None:
    repository = InMemoryGreetingRepository({"en": "Hi {name}"})
    assert await build_greeting("Ada", "en", repository) == "Hi Ada"


async def test_build_greeting_rejects_unknown_language() -> None:
    with pytest.raises(UnsupportedLanguageError):
        await build_greeting("Ada", "xx", InMemoryGreetingRepository({}))
