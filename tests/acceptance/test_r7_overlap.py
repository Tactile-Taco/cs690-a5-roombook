from helpers import DEFAULT_DATE, assert_error, bookings_on, create_booking, valid_booking


def test_r7_overlapping_booking_is_rejected(client):
    create_booking(client, room_id=1, start="09:00", end="10:00")
    assert_error(
        client.post(
            "/api/bookings",
            json=valid_booking(room_id=1, start="09:30", end="10:30"),
        ),
        409,
        "overlap",
    )
    assert len(bookings_on(client, DEFAULT_DATE)) == 1


def test_r7_touching_bookings_are_allowed(client):
    first = client.post(
        "/api/bookings", json=valid_booking(room_id=1, start="09:00", end="10:00")
    )
    assert first.status_code == 201
    second = client.post(
        "/api/bookings", json=valid_booking(room_id=1, start="10:00", end="11:00")
    )
    assert second.status_code == 201
    assert len(bookings_on(client, DEFAULT_DATE)) == 2


def test_r7_same_time_other_room_is_allowed(client):
    first = client.post(
        "/api/bookings", json=valid_booking(room_id=1, start="09:00", end="10:00")
    )
    assert first.status_code == 201
    second = client.post(
        "/api/bookings", json=valid_booking(room_id=2, start="09:00", end="10:00")
    )
    assert second.status_code == 201
    assert len(bookings_on(client, DEFAULT_DATE)) == 2


def test_r7_same_time_other_date_is_allowed(client):
    first = client.post(
        "/api/bookings",
        json=valid_booking(room_id=1, date="2031-03-14", start="09:00", end="10:00"),
    )
    assert first.status_code == 201
    second = client.post(
        "/api/bookings",
        json=valid_booking(room_id=1, date="2031-03-15", start="09:00", end="10:00"),
    )
    assert second.status_code == 201
    assert len(bookings_on(client, "2031-03-14")) == 1
    assert len(bookings_on(client, "2031-03-15")) == 1
