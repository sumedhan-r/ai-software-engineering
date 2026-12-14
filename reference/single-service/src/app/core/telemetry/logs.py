"""Structured logging configuration.

This module configures structured logging with OpenTelemetry integration.
"""

import logging
import os
import sys
from collections.abc import MutableMapping
from typing import Any

import structlog
from opentelemetry import trace

# Set by setup_telemetry() from TelemetryConfig
_service_name: str | None = None
_service_environment: str | None = None


def set_service_identity(name: str, environment: str) -> None:
    """Set the service name and environment added to every log line."""
    global _service_name, _service_environment
    _service_name = name
    _service_environment = environment


def add_opentelemetry_context(
    _logger: structlog.stdlib.BoundLogger,
    _method_name: str,
    event_dict: MutableMapping[str, Any],
) -> MutableMapping[str, Any]:
    """Add OpenTelemetry trace context to log records.

    Args:
        _logger: Structlog bound logger
        _method_name: Method name (unused)
        event_dict: Event dictionary to augment

    Returns:
        MutableMapping: Event dictionary with trace context
    """
    span = trace.get_current_span()
    if span and span.is_recording():
        span_context = span.get_span_context()
        event_dict["trace.id"] = format(span_context.trace_id, "032x")
        event_dict["span.id"] = format(span_context.span_id, "016x")

    # Attribute names follow docs/principles/observability/instrumentation/attributes.md
    event_dict["service.name"] = _service_name or os.getenv("TELEMETRY_SERVICE_NAME", "unknown-service")
    event_dict["service.environment"] = _service_environment or os.getenv("TELEMETRY_ENVIRONMENT", "local")

    return event_dict


def error_attributes(exc: BaseException) -> dict[str, Any]:
    """Return the catalog error fields for a failed unit of work.

    Names follow docs/principles/observability/instrumentation/attributes.md.
    An application exception can set `error_code` (a stable slug) and
    `expected` (True for anticipated failures such as invalid input).
    """
    fields: dict[str, Any] = {
        "outcome": "failure",
        "error": True,
        "exception.type": type(exc).__name__,
        "exception.message": str(exc),
        "exception.expected": bool(getattr(exc, "expected", False)),
    }
    error_code = getattr(exc, "error_code", None)
    if error_code is not None:
        fields["exception.slug"] = str(error_code)
    return fields


def rename_event_to_message(
    _logger: structlog.stdlib.BoundLogger,
    _method_name: str,
    event_dict: MutableMapping[str, Any],
) -> MutableMapping[str, Any]:
    """Rename the 'event' key to 'message' for consistency with logging standards.

    Args:
        _logger: Structlog bound logger
        _method_name: Method name (unused)
        event_dict: Event dictionary

    Returns:
        MutableMapping: Event dictionary with renamed key
    """
    if "event" in event_dict:
        event_dict["message"] = event_dict.pop("event")
    return event_dict


def configure_logging() -> None:
    """Configure structured logging for the application.

    This function sets up:
    - Structlog with JSON rendering
    - OpenTelemetry trace context injection
    - ISO timestamp format
    - Exception formatting
    """
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            add_opentelemetry_context,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            rename_event_to_message,
            structlog.processors.JSONRenderer(ensure_ascii=False),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # Configure Python logging - use plain formatter since structlog handles JSON
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(message)s"))

    # Set logging level to INFO
    log_level = logging.INFO

    # Configure root logger
    logging.basicConfig(level=log_level, handlers=[handler], force=True)

    # Suppress noisy loggers
    logging.getLogger("azure.core.pipeline.policies.http_logging_policy").setLevel(logging.WARNING)
    logging.getLogger("azure.monitor.opentelemetry.exporter.export._base").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)


# Flag to track if logging has been configured
_logging_configured = False


def get_logger(name: str | None) -> structlog.stdlib.BoundLogger:
    """Get a structured logger instance.

    This function automatically configures logging on first call.

    Args:
        name: Logger name (usually __name__)

    Returns:
        structlog.stdlib.BoundLogger: Configured logger
    """
    global _logging_configured
    if not _logging_configured:
        configure_logging()
        _logging_configured = True
    return structlog.stdlib.get_logger(name)


def bind_context(**kwargs: str | float | bool | None) -> None:
    """Bind context variables to be included in all log messages.

    Args:
        **kwargs: Key-value pairs to bind to context

    Example:
        ```python
        bind_context(**{"user.id": "123", "feature": "checkout"})
        logger.info("Processing request")  # Includes user.id and feature
        ```
    """
    structlog.contextvars.bind_contextvars(**kwargs)


def clear_context() -> None:
    """Clear all bound context variables."""
    structlog.contextvars.clear_contextvars()
