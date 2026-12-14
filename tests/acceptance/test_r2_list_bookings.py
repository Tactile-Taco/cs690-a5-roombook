from helpers import DEFAULT_DATE, assert_error, bookings_on, create_booking


def test_r2_empty_date_returns_empty_list(client):
    assert bookings_on(client, "2031-04-01") == []


def test_r2_orders_by_room_then_start(client):
    create_booking(client, room_id=2, start="10:00", end="11:00")
    create_booking(client, room_id=1, start="11:00", end="12:00")
    create_booking(client, room_id=1, start="09:00", end="10:00")

    got = [(b["room_id"], b["start"]) for b in bookings_on(client, DEFAULT_DATE)]
    assert got == [(1, "09:00"), (1, "11:00"), (2, "10:00")]


def test_r2_room_filter_returns_only_that_room(client):
    first = create_booking(client, room_id=1)
    create_booking(client, room_id=2)

    response = client.get(
        "/api/bookings", params={"date": DEFAULT_DATE, "room_id": 1}
    )
    assert response.status_code == 200
    bookings = response.json()
    assert [b["id"] for b in bookings] == [first["id"]]


def test_r2_missing_date_is_invalid_request(client):
    response = client.get("/api/bookings")
    assert_error(response, 422, "invalid_request")


def test_r2_bad_date_format_is_invalid_request(client):
    assert_error(
        client.get("/api/bookings", params={"date": "2031-3-4"}),
        422,
        "invalid_request",
    )
    assert_error(
        client.get("/api/bookings", params={"date": "2031-02-30"}),
        422,
        "invalid_request",
    )
    response = client.get("/api/bookings", params={"date": "2032-02-29"})
    assert response.status_code == 200
    assert response.json() == []


def test_r2_room_filter_errors(client):
    assert_error(
        client.get("/api/bookings", params={"date": DEFAULT_DATE, "room_id": "abc"}),
        422,
        "invalid_request",
    )
    assert_error(
        client.get("/api/bookings", params={"date": DEFAULT_DATE, "room_id": 9}),
        404,
        "room_not_found",
    )
    assert bookings_on(client, DEFAULT_DATE) == []
