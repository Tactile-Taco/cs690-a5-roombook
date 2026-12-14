"""Business rules and validation for RoomBook (R1 to R11)."""

from __future__ import annotations

from datetime import date as calendar_date
import re
from typing import Any

from app import repository
from app.models import AppError, CreateBookingRequest

_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_TIME_RE = re.compile(r"[0-9]{2}:[0-9]{2}")

_MIN_NAME_LEN = 1
_MAX_NAME_LEN = 40
_OPEN_MINUTES = 8 * 60
_CLOSE_MINUTES = 22 * 60
_MAX_DURATION_MINUTES = 180
_MAX_DAILY_BOOKINGS = 2


def _parse_int_param(value: int | str) -> int:
    """Parse a query or path integer according to D2, or raise 422 invalid_request."""
    if isinstance(value, bool):
        raise AppError(422, "invalid_request", "Value must be an integer.")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError as exc:
            raise AppError(422, "invalid_request", "Value must be an integer.") from exc
    raise AppError(422, "invalid_request", "Value must be an integer.")


def _validate_date(value: Any) -> str:
    """Validate YYYY-MM-DD format and real calendar date (R2, R3)."""
    if not isinstance(value, str) or _DATE_RE.fullmatch(value) is None:
        raise AppError(422, "invalid_request", "date must be YYYY-MM-DD.")
    year, month, day = (int(part) for part in value.split("-"))
    try:
        calendar_date(year, month, day)
    except ValueError as exc:
        raise AppError(422, "invalid_request", "date must be a valid calendar day.") from exc
    return value


def _parse_time_24h(value: Any, field_name: str) -> int:
    """Validate HH:MM in 00:00..23:59 and return minutes since midnight (R3)."""
    if not isinstance(value, str) or _TIME_RE.fullmatch(value) is None:
        raise AppError(422, "invalid_request", f"{field_name} must be HH:MM.")
    hour_str, minute_str = value.split(":")
    hour = int(hour_str)
    minute = int(minute_str)
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise AppError(
            422,
            "invalid_request",
            f"{field_name} must be between 00:00 and 23:59.",
        )
    return hour * 60 + minute


def _parse_booking_request(payload: Any) -> tuple[CreateBookingRequest, int, int]:
    """Enforce R3 request shape, field types, and date/time formats."""
    if isinstance(payload, CreateBookingRequest):
        room_id: Any = payload.room_id
        date_val: Any = payload.date
        start_val: Any = payload.start
        end_val: Any = payload.end
        booked_by_val: Any = payload.booked_by
    elif isinstance(payload, dict):
        required = ("room_id", "date", "start", "end", "booked_by")
        if not all(key in payload for key in required):
            raise AppError(422, "invalid_request", "Missing required booking field.")
        room_id = payload["room_id"]
        date_val = payload["date"]
        start_val = payload["start"]
        end_val = payload["end"]
        booked_by_val = payload["booked_by"]
    else:
        raise AppError(422, "invalid_request", "Request body must be a JSON object.")

    if isinstance(room_id, bool) or not isinstance(room_id, int):
        raise AppError(422, "invalid_request", "room_id must be an integer.")
    if not isinstance(booked_by_val, str):
        raise AppError(422, "invalid_request", "booked_by must be a string.")

    valid_date = _validate_date(date_val)
    start_minutes = _parse_time_24h(start_val, "start")
    end_minutes = _parse_time_24h(end_val, "end")

    req = CreateBookingRequest(
        room_id=room_id,
        date=valid_date,
        start=start_val,
        end=end_val,
        booked_by=booked_by_val,
    )
    return req, start_minutes, end_minutes


def _validate_name(booked_by: str) -> str:
    """Enforce R4 trimmed name length 1..40 and return the trimmed name."""
    trimmed = booked_by.strip()
    if not (_MIN_NAME_LEN <= len(trimmed) <= _MAX_NAME_LEN):
        raise AppError(422, "invalid_name")
    return trimmed


def _validate_times(start_minutes: int, end_minutes: int) -> None:
    """Enforce R5 time step, bounds, ordering, and max duration."""
    if start_minutes % 30 != 0 or end_minutes % 30 != 0:
        raise AppError(422, "invalid_time", "Times must be on 30-minute boundaries.")
    if start_minutes < _OPEN_MINUTES or end_minutes > _CLOSE_MINUTES:
        raise AppError(
            422,
            "invalid_time",
            "Bookings must be within library hours (08:00 to 22:00).",
        )
    if start_minutes >= end_minutes:
        raise AppError(422, "invalid_time", "start must be before end.")
    if end_minutes - start_minutes > _MAX_DURATION_MINUTES:
        raise AppError(422, "invalid_time", "Bookings may last at most 3 hours.")


def _overlaps(start_a: str, end_a: str, start_b: str, end_b: str) -> bool:
    """Return True when two [start, end) intervals overlap (touching is allowed)."""
    return start_a < end_b and start_b < end_a


def init_db(db_path: str) -> None:
    """Initialize tables and seed rooms."""
    repository.init_db(db_path)


def list_rooms(db_path: str) -> list[dict[str, Any]]:
    """Return the four rooms ordered by id (R1)."""
    return repository.list_rooms(db_path)


def list_bookings(
    db_path: str,
    date: str | None,
    room_id: int | str | None = None,
) -> list[dict[str, Any]]:
    """Return bookings for a date and optional room filter, ordered by room_id then start (R2)."""
    valid_date = _validate_date(date)
    parsed_room_id: int | None = None
    if room_id is not None:
        parsed_room_id = _parse_int_param(room_id)
        if not repository.room_exists(db_path, parsed_room_id):
            raise AppError(404, "room_not_found")
    return repository.list_bookings(db_path, valid_date, parsed_room_id)


def create_booking(db_path: str, payload: Any) -> dict[str, Any]:
    """Validate and persist a booking in R9 precedence order (R3 to R7, R9, R11)."""
    req, start_minutes, end_minutes = _parse_booking_request(payload)
    trimmed_name = _validate_name(req.booked_by)
    _validate_times(start_minutes, end_minutes)
    if not repository.room_exists(db_path, req.room_id):
        raise AppError(404, "room_not_found")
    with repository.write_transaction(db_path) as conn:
        bookings_on_date = repository.list_bookings(db_path, req.date, conn=conn)
        if any(
            item["room_id"] == req.room_id
            and _overlaps(req.start, req.end, item["start"], item["end"])
            for item in bookings_on_date
        ):
            raise AppError(409, "overlap")
        normalized_name = trimmed_name.casefold()
        daily_count = sum(
            1
            for item in bookings_on_date
            if item["booked_by"].strip().casefold() == normalized_name
        )
        if daily_count >= _MAX_DAILY_BOOKINGS:
            raise AppError(409, "daily_limit")
        return repository.create_booking(
            db_path,
            req.room_id,
            req.date,
            req.start,
            req.end,
            trimmed_name,
            conn=conn,
        )


def delete_booking(db_path: str, booking_id: int | str) -> None:
    """Delete a booking by id, raising 422 or 404 on invalid/missing id (R8)."""
    parsed_id = _parse_int_param(booking_id)
    if not repository.delete_booking(db_path, parsed_id):
        raise AppError(404, "booking_not_found")
