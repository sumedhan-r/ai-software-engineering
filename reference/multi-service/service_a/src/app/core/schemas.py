"""Response models shared by every feature."""

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """Body of every error raised with HTTPException. Listed on routes via `responses=`, so it is in the contract."""

    detail: str
