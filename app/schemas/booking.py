
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class BookingRequest(BaseModel):
    """Incoming interview booking message."""

    session_id: str = Field(
        ...,
        min_length=1,
        max_length=100,
    )

    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
    )


class BookingDetails(BaseModel):
    """Complete interview booking information."""

    name: str
    email: EmailStr
    interview_date: str
    interview_time: str


class BookingResponse(BaseModel):
    """Response from the interview booking API."""

    status: Literal["needs_information", "confirmed"]
    message: str
    missing_fields: list[str] = Field(default_factory=list)
    booking_id: str | None = None
    booking: BookingDetails | None = None
