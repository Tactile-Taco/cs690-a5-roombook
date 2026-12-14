from helpers import DEFAULT_DATE, assert_error, bookings_on, valid_booking


def test_r4_name_is_trimmed(client):
    response = client.post(
        "/api/bookings", json=valid_booking(booked_by="  Ana  ")
    )
    assert response.status_code == 201
    assert response.json()["booked_by"] == "Ana"
    assert bookings_on(client, DEFAULT_DATE)[0]["booked_by"] == "Ana"


def test_r4_name_of_40_characters_is_allowed(client):
    response = client.post("/api/bookings", json=valid_booking(booked_by="a" * 40))
    assert response.status_code == 201
    name = response.json()["booked_by"]
    assert name == "a" * 40
    assert len(name) == 40


def test_r4_name_of_41_characters_is_invalid_name(client):
    assert_error(
        client.post("/api/bookings", json=valid_booking(booked_by="a" * 41)),
        422,
        "invalid_name",
    )
    assert bookings_on(client, DEFAULT_DATE) == []


def test_r4_blank_name_is_invalid_name(client):
    assert_error(
        client.post("/api/bookings", json=valid_booking(booked_by="   ")),
        422,
        "invalid_name",
    )
    assert bookings_on(client, DEFAULT_DATE) == []
