# File: src/admin.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from datetime import datetime
import sqlite3

# Admin blueprint for management views
admin_bp = Blueprint('admin_bp', __name__)

def get_db_connection():
    conn = sqlite3.connect('db/hotel.db')
    conn.row_factory = sqlite3.Row
    return conn

@admin_bp.route('/')
def dashboard():
    conn = get_db_connection()
    total_rooms = conn.execute("SELECT COUNT(*) as count FROM rooms").fetchone()['count']
    total_students = conn.execute("SELECT COUNT(*) as count FROM students").fetchone()['count']
    total_bookings = conn.execute("SELECT COUNT(*) as count FROM bookings").fetchone()['count']
    today = datetime.today().date().isoformat()
    occupied_rooms = conn.execute("""
        SELECT COUNT(DISTINCT room_id) as count
        FROM bookings
        WHERE check_in <= date(?) AND check_out >= date(?)
    """, (today, today)).fetchone()['count']
    conn.close()
    return render_template('admin.html',
        total_rooms=total_rooms, total_students=total_students,
        total_bookings=total_bookings, occupied_rooms=occupied_rooms)

# Room management
@admin_bp.route('/rooms')
def admin_rooms():
    conn = get_db_connection()
    rooms = conn.execute("SELECT * FROM rooms").fetchall()
    conn.close()
    return render_template('admin_rooms.html', rooms=rooms)

@admin_bp.route('/rooms/add', methods=['GET', 'POST'])
def add_room():
    if request.method == 'POST':
        name = request.form.get('name','').strip()
        description = request.form.get('description','').strip()
        capacity = request.form.get('capacity','').strip()
        price = request.form.get('price','').strip()
        if not name or not description or not capacity or not price:
            flash('All fields are required to add a room.', 'danger')
            return redirect(url_for('admin_bp.add_room'))
        conn = get_db_connection()
        conn.execute("INSERT INTO rooms (name, description, capacity, price) VALUES (?, ?, ?, ?)",
                     (name, description, capacity, price))
        conn.commit()
        conn.close()
        flash('Room added successfully.', 'success')
        return redirect(url_for('admin_bp.admin_rooms'))
    return render_template('admin_room_form.html', action='Add', room=None)

@admin_bp.route('/rooms/edit/<int:room_id>', methods=['GET', 'POST'])
def edit_room(room_id):
    conn = get_db_connection()
    room = conn.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
    if not room:
        conn.close()
        flash('Room not found.', 'danger')
        return redirect(url_for('admin_bp.admin_rooms'))
    if request.method == 'POST':
        name = request.form.get('name','').strip()
        description = request.form.get('description','').strip()
        capacity = request.form.get('capacity','').strip()
        price = request.form.get('price','').strip()
        if not name or not description or not capacity or not price:
            flash('All fields are required.', 'danger')
            return redirect(url_for('admin_bp.edit_room', room_id=room_id))
        conn.execute("UPDATE rooms SET name=?, description=?, capacity=?, price=? WHERE id=?",
                     (name, description, capacity, price, room_id))
        conn.commit()
        conn.close()
        flash('Room updated successfully.', 'success')
        return redirect(url_for('admin_bp.admin_rooms'))
    conn.close()
    return render_template('admin_room_form.html', action='Edit', room=room)

@admin_bp.route('/rooms/delete/<int:room_id>')
def delete_room(room_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM rooms WHERE id = ?", (room_id,))
    conn.commit()
    conn.close()
    flash('Room deleted.', 'success')
    return redirect(url_for('admin_bp.admin_rooms'))

# Student management
@admin_bp.route('/students')
def admin_students():
    conn = get_db_connection()
    students = conn.execute("SELECT * FROM students").fetchall()
    conn.close()
    return render_template('admin_students.html', students=students)

@admin_bp.route('/students/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form.get('name','').strip()
        email = request.form.get('email','').strip()
        phone = request.form.get('phone','').strip()
        if not name or not email or not phone:
            flash('All fields are required to add a student.', 'danger')
            return redirect(url_for('admin_bp.add_student'))
        conn = get_db_connection()
        conn.execute("INSERT INTO students (name, email, phone) VALUES (?, ?, ?)",
                     (name, email, phone))
        conn.commit()
        conn.close()
        flash('Student added successfully.', 'success')
        return redirect(url_for('admin_bp.admin_students'))
    return render_template('admin_student_form.html', action='Add', student=None)

@admin_bp.route('/students/edit/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):
    conn = get_db_connection()
    student = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    if not student:
        conn.close()
        flash('Student not found.', 'danger')
        return redirect(url_for('admin_bp.admin_students'))
    if request.method == 'POST':
        name = request.form.get('name','').strip()
        email = request.form.get('email','').strip()
        phone = request.form.get('phone','').strip()
        if not name or not email or not phone:
            flash('All fields are required.', 'danger')
            return redirect(url_for('admin_bp.edit_student', student_id=student_id))
        conn.execute("UPDATE students SET name=?, email=?, phone=? WHERE id=?",
                     (name, email, phone, student_id))
        conn.commit()
        conn.close()
        flash('Student updated successfully.', 'success')
        return redirect(url_for('admin_bp.admin_students'))
    conn.close()
    return render_template('admin_student_form.html', action='Edit', student=student)

@admin_bp.route('/students/delete/<int:student_id>')
def delete_student(student_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()
    flash('Student deleted.', 'success')
    return redirect(url_for('admin_bp.admin_students'))
