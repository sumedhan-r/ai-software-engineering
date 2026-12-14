"""Main FastAPI application entry point.

Follows the pattern from workforce project main.py.
"""

from asgi_correlation_id import CorrelationIdMiddleware
from fastapi import FastAPI
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from app.core.config_loader import load_config
from app.core.lifespan import lifespan
from app.core.telemetry import get_logger
from app.core.telemetry.middleware import StructuredLoggingMiddleware
from app.demo.router import router as demo_router
from app.greetings.router import router as greetings_router
from app.health.router import router as health_router

# Load configuration
config = load_config()

# Get logger
logger = get_logger(__name__)

# Create FastAPI application
app = FastAPI(
    title="Telemetry Sample Application",
    description="Sample application demonstrating hybrid telemetry design patterns",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Instrument FastAPI with OpenTelemetry
# This enables automatic tracing of all HTTP requests
FastAPIInstrumentor.instrument_app(app)
logger.info("FastAPI instrumented for automatic tracing")

# Observability middleware
app.add_middleware(StructuredLoggingMiddleware)
app.add_middleware(
    CorrelationIdMiddleware,
    header_name="X-Correlation-ID",
    update_request_header=True,
)
logger.info("Observability middleware enabled")

# One router per feature
app.include_router(health_router)
app.include_router(greetings_router)
app.include_router(demo_router)


# For local development
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
