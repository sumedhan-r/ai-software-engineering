"""Application lifespan: set up telemetry on startup, flush it on shutdown."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from shared.telemetry import get_logger, load_config, setup_telemetry, shutdown_telemetry

SETTINGS_PATH = Path(__file__).parent / "settings.yaml"

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await setup_telemetry(load_config(SETTINGS_PATH))
    logger.info("Application startup complete")

    yield

    await shutdown_telemetry()
