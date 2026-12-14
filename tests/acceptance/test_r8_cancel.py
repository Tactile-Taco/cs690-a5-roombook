from helpers import DEFAULT_DATE, assert_error, bookings_on, create_booking, valid_booking


def test_r8_delete_returns_204_with_empty_body(client):
    booking = create_booking(client)
    response = client.delete(f"/api/bookings/{booking['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert bookings_on(client, DEFAULT_DATE) == []


def test_r8_cancelled_slot_can_be_booked_again(client):
    booking = create_booking(client)
    assert client.delete(f"/api/bookings/{booking['id']}").status_code == 204
    response = client.post("/api/bookings", json=valid_booking())
    assert response.status_code == 201
    assert len(bookings_on(client, DEFAULT_DATE)) == 1


def test_r8_unknown_id_is_booking_not_found(client):
    existing = create_booking(client)
    assert_error(client.delete("/api/bookings/999999"), 404, "booking_not_found")
    assert [b["id"] for b in bookings_on(client, DEFAULT_DATE)] == [existing["id"]]


def test_r8_non_integer_id_is_invalid_request(client):
    existing = create_booking(client)
    assert_error(client.delete("/api/bookings/abc"), 422, "invalid_request")
    assert [b["id"] for b in bookings_on(client, DEFAULT_DATE)] == [existing["id"]]
