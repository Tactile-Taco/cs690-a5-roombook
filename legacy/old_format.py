"""Converts rows from the old booking system's export (legacy/old_bookings.csv)
into the format of the new backend.

Written years ago for the old system. Nobody remembers every case it handles, and it
has no tests. The plan is to import the old bookings next term, so this code has to
be made safe to change first.

Run it on the sample export:
    python -m legacy.old_format legacy/old_bookings.csv
"""

from __future__ import annotations

from collections.abc import Mapping

ROOMS: dict[str, int] = {"Room A": 1, "Room B": 2, "Room C": 3, "Room D": 4}

MERIDIEM_SEPARATOR = " "
TIME_SEPARATOR = ":"
PM_MERIDIEM = "PM"
PM_HOUR_OFFSET = 12
TWO_DIGIT_WIDTH = 2

INPUT_DATE_SEPARATOR = "/"
OUTPUT_DATE_SEPARATOR = "-"
SHORT_YEAR_LENGTH = 2
CENTURY_PREFIX = "20"


def to_24h(text: str) -> str:
    """Convert a legacy time string (e.g. '9:00 AM' or '08:30') to 24-hour 'HH:MM' format."""
    parts = text.strip().split(MERIDIEM_SEPARATOR)
    time_parts = parts[0].split(TIME_SEPARATOR)
    hour = int(time_parts[0])
    minute = time_parts[1]
    if len(parts) > 1 and parts[1] == PM_MERIDIEM:
        hour += PM_HOUR_OFFSET
    return f"{str(hour).zfill(TWO_DIGIT_WIDTH)}{TIME_SEPARATOR}{minute}"


def parse_old_row(row: Mapping[str, str]) -> dict[str, int | str]:
    """Convert one CSV row from the legacy export into the new booking payload format."""
    room_id = ROOMS[row["room"].strip()]

    day_parts = row["day"].strip().split(INPUT_DATE_SEPARATOR)
    month = day_parts[0]
    day = day_parts[1]
    year = day_parts[2]
    if len(year) == SHORT_YEAR_LENGTH:
        year = f"{CENTURY_PREFIX}{year}"
    date = (
        f"{year}{OUTPUT_DATE_SEPARATOR}"
        f"{month.zfill(TWO_DIGIT_WIDTH)}{OUTPUT_DATE_SEPARATOR}"
        f"{day.zfill(TWO_DIGIT_WIDTH)}"
    )

    name = row["who"].strip()
    booked_by = name[0].upper() + name[1:]

    return {
        "room_id": room_id,
        "date": date,
        "start": to_24h(row["from"]),
        "end": to_24h(row["to"]),
        "booked_by": booked_by,
    }


if __name__ == "__main__":
    import csv
    import sys

    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            print(parse_old_row(row))
