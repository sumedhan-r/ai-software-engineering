"""Greetings HTTP endpoints."""

from fastapi import APIRouter

from app.greetings.schemas import GreetingResponse
from app.greetings.service import build_greeting

router = APIRouter(prefix="/greetings", tags=["greetings"])


@router.get("/{name}", response_model=GreetingResponse)
async def get_greeting(name: str) -> GreetingResponse:
    return GreetingResponse(message=await build_greeting(name))
