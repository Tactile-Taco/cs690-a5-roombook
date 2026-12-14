"""SQLite persistence layer for RoomBook."""

from __future__ import annotations

from contextlib import contextmanager
import sqlite3
from typing import Any, Iterator

SEED_ROOMS: tuple[tuple[int, str, int], ...] = (
    (1, "Quiet Room A", 2),
    (2, "Quiet Room B", 2),
    (3, "Group Room C", 6),
    (4, "Group Room D", 8),
)


@contextmanager
def _connect(db_path: str) -> Iterator[sqlite3.Connection]:
    """Open a SQLite connection for a single operation and always close it."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def _serialize_room(row: sqlite3.Row) -> dict[str, Any]:
    """Return a room dictionary with exactly the three spec fields."""
    return {
        "id": int(row["id"]),
        "name": str(row["name"]),
        "capacity": int(row["capacity"]),
    }


def _serialize_booking(row: sqlite3.Row) -> dict[str, Any]:
    """Return a booking dictionary with exactly the six spec fields."""
    return {
        "id": int(row["id"]),
        "room_id": int(row["room_id"]),
        "date": str(row["date"]),
        "start": str(row["start"]),
        "end": str(row["end"]),
        "booked_by": str(row["booked_by"]),
    }


def init_db(db_path: str) -> None:
    """Create tables if needed and seed the four rooms when rooms is empty."""
    with _connect(db_path) as conn:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS rooms (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    capacity INTEGER NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    room_id INTEGER NOT NULL,
                    date TEXT NOT NULL,
                    start TEXT NOT NULL,
                    end TEXT NOT NULL,
                    booked_by TEXT NOT NULL
                )
                """
            )
            count = conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0]
            if count == 0:
                conn.executemany(
                    "INSERT INTO rooms (id, name, capacity) VALUES (?, ?, ?)",
                    SEED_ROOMS,
                )


def list_rooms(db_path: str) -> list[dict[str, Any]]:
    """Return all rooms ordered by id."""
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT id, name, capacity FROM rooms ORDER BY id ASC"
        ).fetchall()
    return [_serialize_room(row) for row in rows]


def room_exists(db_path: str, room_id: int) -> bool:
    """Return True if a room with the given id exists."""
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT 1 FROM rooms WHERE id = ?",
            (room_id,),
        ).fetchone()
    return row is not None


def list_bookings(
    db_path: str,
    date: str,
    room_id: int | None = None,
) -> list[dict[str, Any]]:
    """Return bookings for a date (optionally filtered by room_id), ordered by room_id then start."""
    with _connect(db_path) as conn:
        if room_id is None:
            rows = conn.execute(
                """
                SELECT id, room_id, date, start, end, booked_by
                FROM bookings
                WHERE date = ?
                ORDER BY room_id ASC, start ASC
                """,
                (date,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, room_id, date, start, end, booked_by
                FROM bookings
                WHERE date = ? AND room_id = ?
                ORDER BY room_id ASC, start ASC
                """,
                (date, room_id),
            ).fetchall()
    return [_serialize_booking(row) for row in rows]


def create_booking(
    db_path: str,
    room_id: int,
    date: str,
    start: str,
    end: str,
    booked_by: str,
) -> dict[str, Any]:
    """Insert a booking and return the serialized booking record."""
    with _connect(db_path) as conn:
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO bookings (room_id, date, start, end, booked_by)
                VALUES (?, ?, ?, ?, ?)
                """,
                (room_id, date, start, end, booked_by),
            )
            booking_id = cursor.lastrowid
            row = conn.execute(
                """
                SELECT id, room_id, date, start, end, booked_by
                FROM bookings
                WHERE id = ?
                """,
                (booking_id,),
            ).fetchone()
    if row is None:
        raise RuntimeError("Inserted booking could not be read back")
    return _serialize_booking(row)


def delete_booking(db_path: str, booking_id: int) -> bool:
    """Delete a booking by id and return True if a row was removed."""
    with _connect(db_path) as conn:
        with conn:
            cursor = conn.execute(
                "DELETE FROM bookings WHERE id = ?",
                (booking_id,),
            )
            return cursor.rowcount > 0
