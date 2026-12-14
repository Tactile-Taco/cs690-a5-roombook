from helpers import DEFAULT_DATE, assert_error, bookings_on, valid_booking


def test_r6_room_must_be_one_of_four(client):
    assert_error(
        client.post("/api/bookings", json=valid_booking(room_id=0)),
        404,
        "room_not_found",
    )
    assert_error(
        client.post("/api/bookings", json=valid_booking(room_id=5)),
        404,
        "room_not_found",
    )
    assert bookings_on(client, DEFAULT_DATE) == []
