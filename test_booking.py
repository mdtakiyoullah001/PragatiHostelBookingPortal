# File: tests/test_booking.py
# Minimal test to insert and delete a booking.

import sqlite3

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

def test_insert_and_cancel_booking():
    conn = sqlite3.connect(':memory:')
    conn.executescript(CREATE_SQL)
    conn.execute("INSERT INTO rooms (name) VALUES ('R1')")
    conn.execute("INSERT INTO students (name) VALUES ('S1')")
    room_id = conn.execute("SELECT id FROM rooms").fetchone()[0]
    student_id = conn.execute("SELECT id FROM students").fetchone()[0]

    conn.execute("INSERT INTO bookings (room_id, student_id, check_in, check_out) VALUES (?, ?, ?, ?)",
                 (room_id, student_id, '2025-11-20', '2025-11-22'))
    conn.commit()
    b = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    assert b == 1

    # delete booking
    conn.execute("DELETE FROM bookings")
    conn.commit()
    b2 = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    assert b2 == 0
    conn.close()
