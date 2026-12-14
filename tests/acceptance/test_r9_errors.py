from helpers import DEFAULT_DATE, assert_error, bookings_on, create_booking, valid_booking


def test_r9_error_body_has_exactly_two_fields(client):
    response = client.post("/api/bookings", json=valid_booking(room_id=9))
    assert_error(response, 404, "room_not_found")
    assert bookings_on(client, DEFAULT_DATE) == []


def test_r9_failed_post_saves_nothing(client):
    assert_error(
        client.post("/api/bookings", json=valid_booking(start="07:00", end="08:00")),
        422,
        "invalid_time",
    )
    assert bookings_on(client, DEFAULT_DATE) == []


def test_r9_failed_delete_saves_nothing(client):
    existing = create_booking(client)
    assert_error(client.delete("/api/bookings/999999"), 404, "booking_not_found")
    assert [b["id"] for b in bookings_on(client, DEFAULT_DATE)] == [existing["id"]]


def test_r9_order_r3_before_r4(client):
    assert_error(
        client.post("/api/bookings", json=valid_booking(room_id="1", booked_by="")),
        422,
        "invalid_request",
    )
    assert bookings_on(client, DEFAULT_DATE) == []


def test_r9_order_r4_to_r7(client):
    create_booking(client, room_id=1, start="09:00", end="10:00")

    # R4 before R5, R6, R7: blank name, bad time, unknown room.
    assert_error(
        client.post(
            "/api/bookings",
            json=valid_booking(booked_by="", start="07:00", room_id=9),
        ),
        422,
        "invalid_name",
    )
    # R5 before R6, R7: valid name, bad time, unknown room.
    assert_error(
        client.post(
            "/api/bookings",
            json=valid_booking(start="07:00", room_id=9),
        ),
        422,
        "invalid_time",
    )
    # R6 before R7: valid name and time, unknown room.
    assert_error(
        client.post("/api/bookings", json=valid_booking(room_id=9)),
        404,
        "room_not_found",
    )
    # R7: valid name and time, room 1, overlapping 09:00-10:00.
    assert_error(
        client.post(
            "/api/bookings",
            json=valid_booking(room_id=1, start="09:30", end="10:30"),
        ),
        409,
        "overlap",
    )
    assert len(bookings_on(client, DEFAULT_DATE)) == 1
