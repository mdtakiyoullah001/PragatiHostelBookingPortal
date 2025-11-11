# File: tests/test_availability.py
# Minimal test for availability query logic using in-memory SQLite DB.

import sqlite3
from datetime import date

CREATE_SQL = """
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL
);
CREATE TABLE rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    capacity INTEGER,
    price REAL
);
CREATE TABLE bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    check_in DATE NOT NULL,
    check_out DATE NOT NULL
);
"""

def test_availability_non_overlapping():
    conn = sqlite3.connect(':memory:')
    conn.executescript(CREATE_SQL)
    # add one room
    conn.execute("INSERT INTO rooms (name) VALUES ('Room A')")
    room_id = conn.execute("SELECT id FROM rooms").fetchone()[0]
    # add booking for Room A from 2025-12-10 to 2025-12-15
    conn.execute("INSERT INTO bookings (room_id, student_id, check_in, check_out) VALUES (?, ?, ?, ?)",
                 (room_id, 1, '2025-12-10', '2025-12-15'))
    conn.commit()

    # search for availability for non-overlapping dates
    start_date = '2025-12-16'
    end_date = '2025-12-18'
    query = """
        SELECT * FROM rooms WHERE id NOT IN (
            SELECT room_id FROM bookings WHERE
            (date(?) BETWEEN check_in AND check_out)
            OR (date(?) BETWEEN check_in AND check_out)
            OR (check_in BETWEEN date(?) AND date(?))
        )
    """
    rooms = conn.execute(query, (start_date, end_date, start_date, end_date)).fetchall()
    assert len(rooms) == 1  # room should be available
    conn.close()
