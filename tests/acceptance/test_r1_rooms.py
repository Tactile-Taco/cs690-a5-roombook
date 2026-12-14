from helpers import EXPECTED_ROOMS, room_fields


def test_r1_rooms_exact_list(client):
    response = client.get("/api/rooms")
    assert response.status_code == 200
    rooms = response.json()
    assert rooms == EXPECTED_ROOMS
    for room in rooms:
        assert set(room.keys()) == room_fields
