"""Greetings HTTP endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.core.schemas import ErrorResponse
from app.greetings.repository import GreetingRepository, get_greeting_repository
from app.greetings.schemas import GreetingResponse
from app.greetings.service import UnsupportedLanguageError, build_greeting

router = APIRouter(prefix="/greetings", tags=["greetings"])


@router.get(
    "/{name}",
    response_model=GreetingResponse,
    responses={404: {"model": ErrorResponse, "description": "No greeting for the requested language"}},
)
async def get_greeting(
    name: str,
    repository: Annotated[GreetingRepository, Depends(get_greeting_repository)],
    language: str = "en",
) -> GreetingResponse:
    try:
        message = await build_greeting(name, language, repository)
    except UnsupportedLanguageError:
        raise HTTPException(status_code=404, detail=f"No greeting for language '{language}'") from None
    return GreetingResponse(message=message)
