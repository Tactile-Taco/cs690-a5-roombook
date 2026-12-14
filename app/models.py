"""Application models and typed errors for RoomBook."""

from __future__ import annotations

from dataclasses import dataclass

ERROR_MESSAGES: dict[str, str] = {
    "invalid_request": "The request is missing required fields or has an invalid format.",
    "invalid_name": "booked_by must be 1 to 40 characters after trimming.",
    "invalid_time": "Times must be 30-minute steps between 08:00 and 22:00, up to 3 hours.",
    "room_not_found": "Room not found.",
    "booking_not_found": "Booking not found.",
    "overlap": "That room is already booked during the requested time.",
    "daily_limit": "You already have 2 bookings on that day. Cancel one to book another.",
}


class AppError(Exception):
    """Typed application error mapped to an R9 JSON error response."""

    def __init__(self, status: int, code: str, message: str | None = None) -> None:
        self.status = status
        self.code = code
        self.message = message if message else ERROR_MESSAGES.get(code, "Request failed.")
        super().__init__(self.message)

    def to_dict(self) -> dict[str, str]:
        """Return the R9 error body with exactly error and message fields."""
        return {"error": self.code, "message": self.message}


@dataclass(frozen=True)
class CreateBookingRequest:
    """Validated input shape for creating a booking."""

    room_id: int
    date: str
    start: str
    end: str
    booked_by: str
