"""Greetings data access: the contract the service depends on, plus its implementations.

The service only knows GreetingRepository. Which implementation is used is decided in
get_greeting_repository(), so adding a Postgres-backed one later doesn't touch the service:
write PostgresGreetingRepository here (using the shared engine/session from core/) and
return it from the provider, e.g. based on settings.
"""

from typing import Protocol


class GreetingRepository(Protocol):
    """Contract for reading greeting templates. A template contains '{name}'."""

    async def get_template(self, language: str) -> str | None: ...


class InMemoryGreetingRepository:
    """Templates kept in memory. Used until the feature needs a database, and in tests."""

    def __init__(self, templates: dict[str, str] | None = None) -> None:
        self._templates = templates or {
            "en": "Hello, {name}!",
            "es": "¡Hola, {name}!",
            "fr": "Bonjour, {name} !",
        }

    async def get_template(self, language: str) -> str | None:
        return self._templates.get(language)


_repository: GreetingRepository = InMemoryGreetingRepository()


def get_greeting_repository() -> GreetingRepository:
    """FastAPI dependency: the one place that decides which implementation the feature uses."""
    return _repository
