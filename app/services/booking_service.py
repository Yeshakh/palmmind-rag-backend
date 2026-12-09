
import json
from datetime import date, time
from uuid import uuid4

from pydantic import ValidationError

from app.db.database import SessionLocal
from app.db.models import Booking
from app.db.redis_client import get_history, save_message
from app.schemas.booking import BookingDetails
from app.services.llm_service import generate_answer


REQUIRED_FIELDS = [
    "name",
    "email",
    "interview_date",
    "interview_time",
]


def extract_booking_information(
    message: str,
    history: list[dict[str, str]],
) -> dict:
    """Extract interview details from a conversation using Gemini."""

    conversation = "\n".join(
        f"{item['role']}: {item['content']}"
        for item in history
    )

    prompt = f"""
You are an interview booking information extraction assistant.

Extract the following information from the conversation:

- name
- email
- interview_date
- interview_time

RULES:
1. Only extract information explicitly provided by the user.
2. Never invent or guess missing information.
3. Use previous conversation messages when relevant.
4. Use YYYY-MM-DD for interview_date.
5. Use 24-hour HH:MM format for interview_time.
6. Return null for information that has not been provided.
7. Return ONLY valid JSON. Do not include Markdown.

EXPECTED JSON FORMAT:
{{
    "name": null,
    "email": null,
    "interview_date": null,
    "interview_time": null
}}

PREVIOUS CONVERSATION:
{conversation}

LATEST USER MESSAGE:
{message}
"""

    response = generate_answer(prompt)

    # Remove Markdown code fences if Gemini includes them.
    cleaned_response = response.strip()

    if cleaned_response.startswith("```"):
        cleaned_response = cleaned_response.split("\n", 1)[1]
        cleaned_response = cleaned_response.rsplit("```", 1)[0].strip()

    try:
        extracted = json.loads(cleaned_response)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            "Gemini returned invalid booking information."
        ) from error

    if not isinstance(extracted, dict):
        raise RuntimeError("Invalid booking information format.")

    return extracted


def process_booking(
    session_id: str,
    message: str,
) -> dict:
    """Extract booking details and save complete bookings."""

    if not session_id.strip():
        raise ValueError("Session ID cannot be empty.")

    if not message.strip():
        raise ValueError("Message cannot be empty.")

    history = get_history(session_id)

    extracted = extract_booking_information(
        message=message,
        history=history,
    )

    # Identify missing information.
    missing_fields = [
        field
        for field in REQUIRED_FIELDS
        if not extracted.get(field)
    ]

    if missing_fields:
        assistant_message = (
            "I need a few more details to complete your interview booking: "
            + ", ".join(missing_fields)
            + ". Please provide them."
        )

        save_message(session_id, "user", message)
        save_message(session_id, "assistant", assistant_message)

        return {
            "status": "needs_information",
            "message": assistant_message,
            "missing_fields": missing_fields,
        }

    # Validate completed booking information.
    try:
        details = BookingDetails.model_validate(extracted)

        date.fromisoformat(details.interview_date)
        time.fromisoformat(details.interview_time)

    except (ValidationError, ValueError):
        assistant_message = (
            "Some booking information is invalid. "
            "Please check your email, interview date "
            "and interview time. Use YYYY-MM-DD for the date "
            "and HH:MM for the time."
        )

        save_message(session_id, "user", message)
        save_message(session_id, "assistant", assistant_message)

        return {
            "status": "needs_information",
            "message": assistant_message,
            "missing_fields": ["email", "interview_date", "interview_time"],
        }

    # Save the completed booking in SQLite.
    booking_id = str(uuid4())

    db = SessionLocal()

    try:
        booking = Booking(
            id=booking_id,
            name=details.name,
            email=str(details.email),
            interview_date=details.interview_date,
            interview_time=details.interview_time,
            status="confirmed",
        )

        db.add(booking)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

    assistant_message = (
        f"Your interview booking has been confirmed, {details.name}!"
    )

    save_message(session_id, "user", message)
    save_message(session_id, "assistant", assistant_message)

    return {
        "status": "confirmed",
        "message": assistant_message,
        "missing_fields": [],
        "booking_id": booking_id,
        "booking": details.model_dump(mode="json"),
    }
