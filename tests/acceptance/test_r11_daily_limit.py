from helpers import DEFAULT_DATE, assert_error, bookings_on, create_booking, valid_booking


def test_r11_third_booking_on_date_is_daily_limit(client):
    first = client.post(
        "/api/bookings", json=valid_booking(room_id=1, start="09:00", end="10:00")
    )
    assert first.status_code == 201
    second = client.post(
        "/api/bookings", json=valid_booking(room_id=2, start="10:00", end="11:00")
    )
    assert second.status_code == 201

    third = client.post(
        "/api/bookings", json=valid_booking(room_id=3, start="11:00", end="12:00")
    )
    assert_error(third, 409, "daily_limit")
    assert len(bookings_on(client, DEFAULT_DATE)) == 2


def test_r11_case_and_spaces_count_as_same_person(client):
    first = client.post(
        "/api/bookings",
        json=valid_booking(room_id=1, start="09:00", end="10:00", booked_by="Ana"),
    )
    assert first.status_code == 201
    second = client.post(
        "/api/bookings",
        json=valid_booking(room_id=2, start="10:00", end="11:00", booked_by=" ana "),
    )
    assert second.status_code == 201

    third = client.post(
        "/api/bookings",
        json=valid_booking(room_id=3, start="11:00", end="12:00", booked_by="ANA"),
    )
    assert_error(third, 409, "daily_limit")
    assert len(bookings_on(client, DEFAULT_DATE)) == 2


def test_r11_cancelling_frees_a_place(client):
    first = create_booking(client, room_id=1, start="09:00", end="10:00")
    create_booking(client, room_id=2, start="10:00", end="11:00")

    assert client.delete(f"/api/bookings/{first['id']}").status_code == 204

    response = client.post(
        "/api/bookings", json=valid_booking(room_id=1, start="09:00", end="10:00")
    )
    assert response.status_code == 201
    assert len(bookings_on(client, DEFAULT_DATE)) == 2


def test_r11_other_date_or_person_is_not_limited(client):
    create_booking(client, room_id=1, start="09:00", end="10:00")
    create_booking(client, room_id=2, start="10:00", end="11:00")

    other_date = client.post(
        "/api/bookings",
        json=valid_booking(
            room_id=3, date="2031-03-15", start="09:00", end="10:00"
        ),
    )
    assert other_date.status_code == 201

    other_person = client.post(
        "/api/bookings",
        json=valid_booking(room_id=3, start="11:00", end="12:00", booked_by="Bo"),
    )
    assert other_person.status_code == 201


def test_r11_overlap_is_reported_before_daily_limit(client):
    create_booking(client, room_id=1, start="09:00", end="10:00")
    create_booking(client, room_id=2, start="10:00", end="11:00")

    response = client.post(
        "/api/bookings", json=valid_booking(room_id=1, start="09:30", end="10:30")
    )
    assert_error(response, 409, "overlap")
    assert len(bookings_on(client, DEFAULT_DATE)) == 2
