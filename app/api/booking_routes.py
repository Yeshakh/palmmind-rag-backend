
from fastapi import APIRouter, HTTPException

from app.schemas.booking import BookingRequest, BookingResponse
from app.services.booking_service import process_booking


router = APIRouter(
    prefix="/api/v1/bookings",
    tags=["Bookings"],
)


@router.post("/", response_model=BookingResponse)
def create_booking(request: BookingRequest) -> BookingResponse:
    """Extract booking details and create an interview booking."""

    try:
        result = process_booking(
            session_id=request.session_id,
            message=request.message,
        )
        return BookingResponse(**result)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing the booking.",
        ) from error
