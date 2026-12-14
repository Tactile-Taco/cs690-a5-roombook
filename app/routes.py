"""HTTP routes for RoomBook."""

from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse

from app import service
from app.models import AppError

router = APIRouter()


@router.get("/api/rooms")
def get_rooms(request: Request) -> list[dict[str, Any]]:
    """Return the four rooms ordered by id (R1)."""
    return service.list_rooms(request.app.state.db_path)


@router.get("/api/bookings")
def get_bookings(request: Request) -> list[dict[str, Any]]:
    """Return bookings for a date and optional room filter (R2)."""
    date = request.query_params.get("date")
    room_id = request.query_params.get("room_id")
    return service.list_bookings(request.app.state.db_path, date, room_id)


@router.post("/api/bookings")
async def post_booking(request: Request) -> JSONResponse:
    """Parse JSON body and create a booking (R3 to R7, R9)."""
    raw = await request.body()
    try:
        payload = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AppError(422, "invalid_request", "Request body must be valid JSON.") from exc
    booking = service.create_booking(request.app.state.db_path, payload)
    return JSONResponse(status_code=201, content=booking)


@router.delete("/api/bookings/{booking_id}")
def delete_booking(request: Request, booking_id: str) -> Response:
    """Cancel a booking by id (R8)."""
    service.delete_booking(request.app.state.db_path, booking_id)
    return Response(status_code=204)
