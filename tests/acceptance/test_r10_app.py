from helpers import DEFAULT_DATE, bookings_on, create_booking


def test_r10_same_path_sees_saved_data(new_client):
    first = new_client("a.db")
    booking = create_booking(first)

    restarted = new_client("a.db")
    assert [b["id"] for b in bookings_on(restarted, DEFAULT_DATE)] == [booking["id"]]


def test_r10_different_paths_do_not_share_data(new_client):
    first = new_client("a.db")
    create_booking(first)

    other = new_client("b.db")
    assert bookings_on(other, DEFAULT_DATE) == []


def test_r10_serves_page_and_assets(client):
    page = client.get("/")
    assert page.status_code == 200
    assert "RoomBook" in page.text

    script = client.get("/app.js")
    assert script.status_code == 200
    assert "/api/bookings" in script.text

    styles = client.get("/styles.css")
    assert styles.status_code == 200
