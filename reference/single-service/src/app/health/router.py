"""Health check endpoints.

This module provides health check endpoints for the application.
"""

from fastapi import APIRouter

from app.core.telemetry import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["health"])


@router.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {
        "message": "Welcome to Telemetry Sample Application",
        "docs": "/docs",
        "demo_endpoints": "/demo/*",
        "greetings": "/greetings/{name}",
    }


@router.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint.

    This endpoint is typically excluded from tracing to reduce noise.
    """
    return {"status": "healthy"}
