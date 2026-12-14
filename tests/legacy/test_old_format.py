import pytest

from legacy.old_format import parse_old_row, to_24h


def _row(**overrides):
    row = {
        "room": "Room A",
        "day": "3/14/2031",
        "from": "9:00 AM",
        "to": "10:30 AM",
        "who": "ana",
    }
    row.update(overrides)
    return row


def test_legacy_to_24h_am_and_pm():
    assert to_24h("9:00 AM") == "09:00"
    assert to_24h("9:00 PM") == "21:00"


# BUG: pinned, not fixed
def test_legacy_to_24h_lowercase_pm_is_ignored():
    assert to_24h("3:00 pm") == "03:00"


# BUG: pinned, not fixed
def test_legacy_to_24h_noon_is_24_00():
    assert to_24h("12:00 PM") == "24:00"


# BUG: pinned, not fixed
def test_legacy_to_24h_midnight_is_12_00():
    assert to_24h("12:00 AM") == "12:00"


# BUG: pinned, not fixed
def test_legacy_to_24h_minutes_are_not_padded():
    assert to_24h("9:5 AM") == "09:5"


def test_legacy_to_24h_without_meridiem_is_unchanged():
    assert to_24h("08:30") == "08:30"


def test_legacy_to_24h_strips_surrounding_space():
    assert to_24h(" 3:00 PM ") == "15:00"


def test_legacy_to_24h_ignores_trailing_tokens():
    assert to_24h("9:00 AM extra") == "09:00"


def test_legacy_to_24h_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        to_24h("")


def test_legacy_to_24h_missing_minutes_raises_index_error():
    with pytest.raises(IndexError):
        to_24h("9")


def test_legacy_parse_old_row_normal_row():
    assert parse_old_row(_row()) == {
        "room_id": 1,
        "date": "2031-03-14",
        "start": "09:00",
        "end": "10:30",
        "booked_by": "Ana",
    }


def test_legacy_parse_old_row_room_map():
    assert parse_old_row(_row(room="Room A"))["room_id"] == 1
    assert parse_old_row(_row(room="Room B"))["room_id"] == 2
    assert parse_old_row(_row(room="Room C"))["room_id"] == 3
    assert parse_old_row(_row(room="Room D"))["room_id"] == 4


def test_legacy_parse_old_row_two_digit_year_and_padding():
    row = _row(room="Room C", day="12/1/31", **{"from": "10:00 AM", "to": "11:30 AM"})
    assert parse_old_row(row)["date"] == "2031-12-01"


def test_legacy_parse_old_row_zero_pads_month_and_day():
    row = _row(room="Room D", day="03/02/2031", **{"from": "8:30", "to": "10:00", "who": "lee"})
    parsed = parse_old_row(row)
    assert parsed["date"] == "2031-03-02"
    assert parsed["start"] == "08:30"
    assert parsed["end"] == "10:00"


# BUG: pinned, not fixed
def test_legacy_parse_old_row_trims_and_capitalizes_only_first_letter():
    row = _row(
        room="Room B",
        day="3/14/2031",
        **{"from": "1:00 PM", "to": "2:00 PM", "who": "  bo chen"},
    )
    assert parse_old_row(row)["booked_by"] == "Bo chen"


# BUG: pinned, not fixed
def test_legacy_parse_old_row_noon_start_is_24_30():
    row = _row(
        room="Room A",
        day="3/15/2031",
        **{"from": "12:30 PM", "to": "2:00 PM", "who": "sam"},
    )
    assert parse_old_row(row)["start"] == "24:30"


# BUG: pinned, not fixed
def test_legacy_parse_old_row_lowercase_pm_is_ignored():
    row = _row(
        room="Room B",
        day="3/15/2031",
        **{"from": "3:00 pm", "to": "4:00 pm", "who": "Mia"},
    )
    parsed = parse_old_row(row)
    assert parsed["start"] == "03:00"
    assert parsed["end"] == "04:00"


def test_legacy_parse_old_row_unknown_room_raises_key_error():
    with pytest.raises(KeyError):
        parse_old_row(_row(room="Room E"))


def test_legacy_parse_old_row_empty_name_raises_index_error():
    with pytest.raises(IndexError):
        parse_old_row(_row(who="  "))


def test_legacy_parse_old_row_bad_day_raises_index_error():
    with pytest.raises(IndexError):
        parse_old_row(_row(day="3-14-2031"))


def test_legacy_parse_old_row_missing_who_raises_key_error():
    row = _row()
    del row["who"]
    with pytest.raises(KeyError):
        parse_old_row(row)
