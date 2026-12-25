"""greetings_service entry point."""

from fastapi import FastAPI
from shared.telemetry.middleware import instrument_fastapi

from app.core.lifespan import lifespan
from app.greetings.router import router as greetings_router
from app.health.router import router as health_router

app = FastAPI(title="greetings_service", version="1.0.0", lifespan=lifespan)
instrument_fastapi(app)
app.include_router(health_router)
app.include_router(greetings_router)
