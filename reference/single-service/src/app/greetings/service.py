"""Greetings business logic, instrumented where it lives."""

from app.core.telemetry import add_span_attributes, get_logger, instrument

logger = get_logger(__name__)


@instrument(span_name="greetings.build")
async def build_greeting(name: str) -> str:
    add_span_attributes(greeting_name_length=len(name))
    logger.info("Building greeting", name=name)
    return f"Hello, {name}!"
