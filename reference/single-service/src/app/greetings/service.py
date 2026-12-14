"""Greetings business logic, instrumented where it lives. Depends on the repository contract only."""

from app.core.telemetry import add_span_attributes, get_logger, instrument
from app.greetings.repository import GreetingRepository

logger = get_logger(__name__)


class UnsupportedLanguageError(Exception):
    """No greeting template exists for the requested language."""


@instrument(span_name="greetings.build")
async def build_greeting(name: str, language: str, repository: GreetingRepository) -> str:
    add_span_attributes(**{"greetings.language": language, "greetings.name_length": len(name)})

    template = await repository.get_template(language)
    if template is None:
        raise UnsupportedLanguageError(language)

    logger.info("Building greeting", **{"greetings.language": language})
    return template.format(name=name)
