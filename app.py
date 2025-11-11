# File: src/app.py
from flask import Flask, Blueprint, render_template, request, redirect, url_for, flash, session
import sqlite3
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Replace with a secure key

def get_db_connection():
    conn = sqlite3.connect('db/hotel.db')
    conn.row_factory = sqlite3.Row
    return conn

# Main blueprint for user/student routes
app_bp = Blueprint('app_bp', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'student_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('app_bp.login'))
        return f(*args, **kwargs)
    return decorated_function

@app_bp.route('/')
def index():
    return render_template('index.html')

@app_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name','').strip()
        email = request.form.get('email','').strip()
        phone = request.form.get('phone','').strip()
        if not name or not email or not phone:
            flash('All fields are required.', 'danger')
            return redirect(url_for('app_bp.register'))
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO students (name, email, phone) VALUES (?, ?, ?)",
                       (name, email, phone))
        conn.commit()
        student_id = cursor.lastrowid
        conn.close()
        session['student_id'] = student_id
        flash('Registration successful!', 'success')
        return redirect(url_for('app_bp.index'))
    return render_template('register.html')

@app_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        student_id = request.form.get('student_id','').strip()
        if not student_id:
            flash('Please enter your Student ID.', 'danger')
            return redirect(url_for('app_bp.login'))
        conn = get_db_connection()
        student = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
        conn.close()
        if student:
            session['student_id'] = student_id
            flash('Logged in successfully.', 'success')
            return redirect(url_for('app_bp.index'))
        else:
            flash('Student not found.', 'danger')
            return redirect(url_for('app_bp.login'))
    return render_template('login.html')

@app_bp.route('/logout')
def logout():
    session.pop('student_id', None)
    flash('Logged out successfully.', 'success')
    return redirect(url_for('app_bp.index'))

@app_bp.route('/rooms')
def rooms():
    conn = get_db_connection()
    rooms = conn.execute("SELECT * FROM rooms").fetchall()
    conn.close()
    return render_template('rooms.html', rooms=rooms)

@app_bp.route('/rooms/<int:room_id>')
def room_detail(room_id):
    conn = get_db_connection()
    room = conn.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
    conn.close()
    if room is None:
        flash('Room not found.', 'danger')
        return redirect(url_for('app_bp.rooms'))
    return render_template('room_detail.html', room=room)

@app_bp.route('/search', methods=['GET', 'POST'])
def search():
    rooms = []
    if request.method == 'POST':
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        if not start_date or not end_date:
            flash('Please provide both start and end dates.', 'danger')
            return redirect(url_for('app_bp.search'))
        try:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            if start_dt > end_dt:
                flash('Start date must be before end date.', 'danger')
                return redirect(url_for('app_bp.search'))
        except ValueError:
            flash('Invalid date format.', 'danger')
            return redirect(url_for('app_bp.search'))
        conn = get_db_connection()
        # Query rooms not booked in the date range
        query = """
            SELECT * FROM rooms WHERE id NOT IN (
                SELECT room_id FROM bookings WHERE
                (date(?) BETWEEN check_in AND check_out)
                OR (date(?) BETWEEN check_in AND check_out)
                OR (check_in BETWEEN date(?) AND date(?))
            )
        """
        rooms = conn.execute(query, (start_date, end_date, start_date, end_date)).fetchall()
        conn.close()
    return render_template('search.html', rooms=rooms)

@app_bp.route('/book/<int:room_id>', methods=['GET', 'POST'])
@login_required
def book(room_id):
    conn = get_db_connection()
    room = conn.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
    if room is None:
        conn.close()
        flash('Room not found.', 'danger')
        return redirect(url_for('app_bp.rooms'))
    if request.method == 'POST':
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        student_id = session.get('student_id')
        if not start_date or not end_date:
            flash('Please provide both dates.', 'danger')
            return redirect(url_for('app_bp.book', room_id=room_id))
        if start_date > end_date:
            flash('Start date must be before end date.', 'danger')
            return redirect(url_for('app_bp.book', room_id=room_id))
        # Check availability
        conflict = conn.execute(
            "SELECT * FROM bookings WHERE room_id = ? AND NOT (check_out < ? OR check_in > ?)",
            (room_id, start_date, end_date)).fetchone()
        if conflict:
            flash('Room is not available for selected dates.', 'danger')
            conn.close()
            return redirect(url_for('app_bp.book', room_id=room_id))
        conn.execute("INSERT INTO bookings (room_id, student_id, check_in, check_out) VALUES (?, ?, ?, ?)",
                     (room_id, student_id, start_date, end_date))
        conn.commit()
        conn.close()
        flash('Booking successful!', 'success')
        return redirect(url_for('app_bp.bookings'))
    conn.close()
    return render_template('book.html', room=room)

@app_bp.route('/bookings')
@login_required
def bookings():
    student_id = session.get('student_id')
    conn = get_db_connection()
    bookings = conn.execute("""
        SELECT b.id, b.check_in, b.check_out, r.name as room_name
        FROM bookings b JOIN rooms r ON b.room_id = r.id
        WHERE b.student_id = ?
    """, (student_id,)).fetchall()
    conn.close()
    return render_template('bookings.html', bookings=bookings)

@app_bp.route('/cancel/<int:booking_id>')
@login_required
def cancel(booking_id):
    student_id = session.get('student_id')
    conn = get_db_connection()
    booking = conn.execute("SELECT * FROM bookings WHERE id = ? AND student_id = ?", (booking_id, student_id)).fetchone()
    if booking:
        conn.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
        conn.commit()
        flash('Booking cancelled.', 'success')
    else:
        flash('Booking not found or unauthorized.', 'danger')
    conn.close()
    return redirect(url_for('app_bp.bookings'))

@app_bp.route('/student_profile')
@login_required
def student_profile():
    student_id = session.get('student_id')
    conn = get_db_connection()
    student = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    bookings = conn.execute("""
        SELECT b.id, b.check_in, b.check_out, r.name as room_name
        FROM bookings b JOIN rooms r ON b.room_id = r.id
        WHERE b.student_id = ?
    """, (student_id,)).fetchall()
    conn.close()
    return render_template('student_profile.html', student=student, bookings=bookings)

# Register the student blueprint
app.register_blueprint(app_bp)

# Import and register admin blueprint (with URL prefix '/admin')
from src.admin import admin_bp
app.register_blueprint(admin_bp, url_prefix='/admin')

if __name__ == '__main__':
    app.run(debug=True)
