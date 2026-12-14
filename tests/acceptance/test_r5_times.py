from helpers import DEFAULT_DATE, assert_error, bookings_on, valid_booking


def test_r5_minutes_must_be_00_or_30(client):
    assert_error(
        client.post("/api/bookings", json=valid_booking(start="09:15", end="10:00")),
        422,
        "invalid_time",
    )
    assert bookings_on(client, DEFAULT_DATE) == []


def test_r5_outside_opening_hours_is_invalid_time(client):
    assert_error(
        client.post("/api/bookings", json=valid_booking(start="07:30", end="08:00")),
        422,
        "invalid_time",
    )
    assert_error(
        client.post("/api/bookings", json=valid_booking(start="21:30", end="22:30")),
        422,
        "invalid_time",
    )
    assert bookings_on(client, DEFAULT_DATE) == []


def test_r5_start_must_be_before_end(client):
    assert_error(
        client.post("/api/bookings", json=valid_booking(start="10:00", end="10:00")),
        422,
        "invalid_time",
    )
    assert_error(
        client.post("/api/bookings", json=valid_booking(start="11:00", end="10:00")),
        422,
        "invalid_time",
    )
    assert bookings_on(client, DEFAULT_DATE) == []


def test_r5_boundaries_are_allowed(client):
    response = client.post(
        "/api/bookings", json=valid_booking(start="08:00", end="11:00")
    )
    assert response.status_code == 201
    response = client.post(
        "/api/bookings", json=valid_booking(start="21:00", end="22:00")
    )
    assert response.status_code == 201
    assert len(bookings_on(client, DEFAULT_DATE)) == 2


def test_r5_longer_than_three_hours_is_invalid_time(client):
    assert_error(
        client.post("/api/bookings", json=valid_booking(start="08:00", end="11:30")),
        422,
        "invalid_time",
    )
    assert bookings_on(client, DEFAULT_DATE) == []
