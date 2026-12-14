"""Shared helpers and spec-derived constants for RoomBook acceptance tests.

Contains no test functions and does not import ``app``.
"""

from __future__ import annotations

DEFAULT_DATE = "2031-03-14"

room_fields = {"id", "name", "capacity"}
booking_fields = {"id", "room_id", "date", "start", "end", "booked_by"}

EXPECTED_ROOMS = [
    {"id": 1, "name": "Quiet Room A", "capacity": 2},
    {"id": 2, "name": "Quiet Room B", "capacity": 2},
    {"id": 3, "name": "Group Room C", "capacity": 6},
    {"id": 4, "name": "Group Room D", "capacity": 8},
]


def valid_booking(**overrides: object) -> dict[str, object]:
    """Return a valid POST /api/bookings payload with optional overrides."""
    payload: dict[str, object] = {
        "room_id": 1,
        "date": DEFAULT_DATE,
        "start": "09:00",
        "end": "10:00",
        "booked_by": "Ana",
    }
    payload.update(overrides)
    return payload


def assert_error(response, status: int, code: str) -> None:
    """Assert the R9 error body: exactly two fields, matching error code, string message.

    Never compares the message text.
    """
    assert response.status_code == status
    body = response.json()
    assert isinstance(body, dict)
    assert set(body.keys()) == {"error", "message"}
    assert body["error"] == code
    assert isinstance(body["message"], str)


def bookings_on(client, date: str) -> list[dict[str, object]]:
    """GET /api/bookings?date=..., assert 200 and a list, and return it."""
    response = client.get("/api/bookings", params={"date": date})
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    return data


def create_booking(client, **overrides: object) -> dict[str, object]:
    """POST a valid booking, assert 201, and return its JSON body."""
    response = client.post("/api/bookings", json=valid_booking(**overrides))
    assert response.status_code == 201
    return response.json()
