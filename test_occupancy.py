# File: tests/test_occupancy.py
# Minimal test for occupancy calculation.

import sqlite3
from datetime import date

CREATE_SQL = """
CREATE TABLE rooms (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT);
CREATE TABLE students (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT);
CREATE TABLE bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    check_in DATE NOT NULL,
    check_out DATE NOT NULL
);
"""

def test_occupied_rooms_today():
    conn = sqlite3.connect(':memory:')
    conn.executescript(CREATE_SQL)
    conn.execute("INSERT INTO rooms (name) VALUES ('R1'), ('R2')")
    conn.execute("INSERT INTO students (name) VALUES ('S1')")

    # mark R1 as occupied today (use an example date)
    today = '2025-11-11'
    conn.execute("INSERT INTO bookings (room_id, student_id, check_in, check_out) VALUES (?, ?, ?, ?)",
                 (1, 1, today, today))
    conn.commit()

    occupied = conn.execute("""
        SELECT COUNT(DISTINCT room_id) as count
        FROM bookings
        WHERE check_in <= date(?) AND check_out >= date(?)
    """, (today, today)).fetchone()[0]

    assert occupied == 1
    conn.close()
