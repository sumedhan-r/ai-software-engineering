"""FastAPI integration: request logging middleware and one-call app wiring.

Needs the [fastapi] extra. Not imported by shared.telemetry, so services
without a web server (workers, cron jobs) never load it.
"""

import time
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import FastAPI
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from shared.telemetry.logs import clear_context, error_attributes, get_logger


class StructuredLoggingMiddleware(BaseHTTPMiddleware):
    """Log one wide event per HTTP request (OBS-1).

    The event is written when the request ends. Attribute names follow
    docs/principles/observability/instrumentation/attributes.md:
    - outcome, work.duration_ms
    - feature (the route's first tag), http.route, http.request.method, url.path
    - http.response.status_code, or the error fields on an unhandled exception

    trace.id, span.id, service.name and service.environment are added by the
    logging processors. The trace id is the only correlation identifier (OBS-5).
    """

    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)
        self.logger = get_logger(__name__)

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        # Context bound during the request appears on every log line written while it runs
        clear_context()
        start_time = time.perf_counter()
        fields: dict[str, Any] = {
            "http.request.method": request.method,
            "url.path": request.url.path,
        }

        try:
            response = await call_next(request)
        except Exception as e:
            fields.update(_route_fields(request))
            fields.update(error_attributes(e))
            fields["work.duration_ms"] = _elapsed_ms(start_time)
            self.logger.exception("request", **fields)
            raise
        else:
            fields.update(_route_fields(request))
            fields["http.response.status_code"] = response.status_code
            fields["outcome"] = "failure" if response.status_code >= 500 else "success"
            fields["work.duration_ms"] = _elapsed_ms(start_time)
            self.logger.info("request", **fields)
            return response
        finally:
            clear_context()


def _route_fields(request: Request) -> dict[str, Any]:
    """Return feature and http.route from the matched route, once routing has run."""
    route = request.scope.get("route")
    if route is None:
        return {}
    fields: dict[str, Any] = {"http.route": getattr(route, "path", None)}
    tags = getattr(route, "tags", None)
    if tags:
        fields["feature"] = str(tags[0])
    return fields


def _elapsed_ms(start_time: float) -> float:
    return round((time.perf_counter() - start_time) * 1000, 2)


def instrument_fastapi(app: FastAPI) -> None:
    """Add tracing and request logging to a FastAPI app.

    Call once, right after creating the app:

        app = FastAPI(lifespan=lifespan)
        instrument_fastapi(app)
    """
    FastAPIInstrumentor.instrument_app(app)
    app.add_middleware(StructuredLoggingMiddleware)
