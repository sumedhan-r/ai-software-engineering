"""Telemetry: tracing, structured logging, sampling and exporters.

Import from this package, not from its modules:

    from app.core.telemetry import get_logger, instrument

Feature code only uses the instrumentation helpers (instrument, create_span,
add_span_attributes, add_span_event, get_logger, bind_context). Setup and
shutdown are called once, from core/lifespan.py.
The FastAPI middleware is imported directly (app.core.telemetry.middleware)
by main.py, so the rest of the package stays framework-agnostic.
"""

from app.core.telemetry.config import TelemetryConfig
from app.core.telemetry.logs import bind_context, clear_context, get_logger
from app.core.telemetry.setup import setup_telemetry, shutdown_telemetry, telemetry_health_check
from app.core.telemetry.tracing import add_span_attributes, add_span_event, create_span, instrument

__all__ = [
    "TelemetryConfig",
    "add_span_attributes",
    "add_span_event",
    "bind_context",
    "clear_context",
    "create_span",
    "get_logger",
    "instrument",
    "setup_telemetry",
    "shutdown_telemetry",
    "telemetry_health_check",
]
