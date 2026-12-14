from helpers import DEFAULT_DATE, assert_error, bookings_on, booking_fields, valid_booking


def test_r3_post_creates_booking_with_exact_fields(client):
    payload = valid_booking(booked_by="Ana")
    response = client.post("/api/bookings", json=payload)
    assert response.status_code == 201
    booking = response.json()
    assert set(booking.keys()) == booking_fields
    assert type(booking["id"]) is int
    assert booking["room_id"] == 1
    assert booking["date"] == "2031-03-14"
    assert booking["start"] == "09:00"
    assert booking["end"] == "10:00"
    assert booking["booked_by"] == "Ana"
    assert [b["id"] for b in bookings_on(client, DEFAULT_DATE)] == [booking["id"]]


def test_r3_extra_fields_are_ignored(client):
    payload = valid_booking(note="x", capacity=99)
    response = client.post("/api/bookings", json=payload)
    assert response.status_code == 201
    booking = response.json()
    assert set(booking.keys()) == booking_fields
    assert "note" not in booking
    assert "capacity" not in booking


def test_r3_missing_or_wrong_type_is_invalid_request(client):
    missing = valid_booking()
    del missing["end"]
    assert_error(
        client.post("/api/bookings", json=missing), 422, "invalid_request"
    )
    assert_error(
        client.post("/api/bookings", json=valid_booking(room_id="1")),
        422,
        "invalid_request",
    )
    assert bookings_on(client, DEFAULT_DATE) == []


def test_r3_malformed_or_non_object_body_is_invalid_request(client):
    headers = {"Content-Type": "application/json"}
    assert_error(
        client.post("/api/bookings", content="{", headers=headers),
        422,
        "invalid_request",
    )
    assert_error(
        client.post("/api/bookings", content="[]", headers=headers),
        422,
        "invalid_request",
    )
    assert bookings_on(client, DEFAULT_DATE) == []


def test_r3_bad_date_or_time_format_is_invalid_request(client):
    assert_error(
        client.post("/api/bookings", json=valid_booking(date="2031-02-30")),
        422,
        "invalid_request",
    )
    assert_error(
        client.post("/api/bookings", json=valid_booking(start="9:00")),
        422,
        "invalid_request",
    )
    assert_error(
        client.post("/api/bookings", json=valid_booking(start="24:00")),
        422,
        "invalid_request",
    )
    assert bookings_on(client, DEFAULT_DATE) == []
