"""Telemetry: tracing, structured logging, sampling and exporters.

Import from this package, not from its modules:

    from shared.telemetry import get_logger, instrument

Each service calls load_config() + setup_telemetry() once at startup and
shutdown_telemetry() on exit. Feature code only uses the instrumentation
helpers (instrument, create_span, add_span_attributes, add_span_event,
get_logger, bind_context).

Web services also call shared.telemetry.middleware.instrument_fastapi(app).
It is not imported here, so the package works without FastAPI installed.
"""

from shared.telemetry.config import TelemetryConfig, load_config
from shared.telemetry.logs import bind_context, clear_context, get_logger
from shared.telemetry.setup import setup_telemetry, shutdown_telemetry, telemetry_health_check
from shared.telemetry.tracing import add_span_attributes, add_span_event, create_span, instrument

__all__ = [
    "TelemetryConfig",
    "add_span_attributes",
    "add_span_event",
    "bind_context",
    "clear_context",
    "create_span",
    "get_logger",
    "instrument",
    "load_config",
    "setup_telemetry",
    "shutdown_telemetry",
    "telemetry_health_check",
]
