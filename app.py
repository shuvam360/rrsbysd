import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret_key"  # for session handling

DB_NAME = "railway.db"

# -----------------------------
# Database Setup
# -----------------------------
def setup_database():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT NOT NULL
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS trains (
        number TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        seats INTEGER NOT NULL,
        available INTEGER NOT NULL
    )""")
    
    # Check if date and time columns exist, if not add them
    c.execute("PRAGMA table_info(trains)")
    columns = [column[1] for column in c.fetchall()]
    if 'date' not in columns:
        c.execute("ALTER TABLE trains ADD COLUMN date TEXT DEFAULT ''")
    if 'time' not in columns:
        c.execute("ALTER TABLE trains ADD COLUMN time TEXT DEFAULT ''")

    c.execute("""CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        train_no TEXT NOT NULL,
        seat_no INTEGER NOT NULL,
        FOREIGN KEY (username) REFERENCES users(username),
        FOREIGN KEY (train_no) REFERENCES trains(number)
    )""")
    
    # Check if ac_type column exists, if not add it
    c.execute("PRAGMA table_info(bookings)")
    columns = [column[1] for column in c.fetchall()]
    if 'ac_type' not in columns:
        c.execute("ALTER TABLE bookings ADD COLUMN ac_type TEXT DEFAULT 'Non-AC'")

    # Add dummy trains if table is empty
    c.execute("SELECT COUNT(*) FROM trains")
    train_count = c.fetchone()[0]
    
    if train_count == 0:
        from datetime import datetime, timedelta
        # Generate dates for next 7 days
        base_date = datetime.now()
        dummy_trains = [
            ('TR001', 'Rajdhani Express', 150, 150, (base_date + timedelta(days=1)).strftime('%Y-%m-%d'), '08:00'),
            ('TR002', 'Shatabdi Express', 120, 120, (base_date + timedelta(days=1)).strftime('%Y-%m-%d'), '09:30'),
            ('TR003', 'Duronto Express', 200, 200, (base_date + timedelta(days=2)).strftime('%Y-%m-%d'), '10:15'),
            ('TR004', 'Garib Rath', 180, 180, (base_date + timedelta(days=2)).strftime('%Y-%m-%d'), '14:00'),
            ('TR005', 'Gatimaan Express', 100, 100, (base_date + timedelta(days=3)).strftime('%Y-%m-%d'), '06:00'),
            ('TR006', 'Tejas Express', 110, 110, (base_date + timedelta(days=3)).strftime('%Y-%m-%d'), '11:30'),
            ('TR007', 'Humsafar Express', 170, 170, (base_date + timedelta(days=4)).strftime('%Y-%m-%d'), '16:45'),
            ('TR008', 'Vande Bharat Express', 90, 90, (base_date + timedelta(days=4)).strftime('%Y-%m-%d'), '07:20'),
            ('TR009', 'Intercity Express', 140, 140, (base_date + timedelta(days=5)).strftime('%Y-%m-%d'), '13:15'),
            ('TR010', 'Superfast Express', 160, 160, (base_date + timedelta(days=5)).strftime('%Y-%m-%d'), '18:30')
        ]
        
        c.executemany("INSERT INTO trains (number, name, seats, available, date, time) VALUES (?, ?, ?, ?, ?, ?)", dummy_trains)
        print("✅ Added 10 dummy trains to the database with dates and times")

    conn.commit()
    conn.close()

setup_database()

# -----------------------------
# Routes
# -----------------------------
@app.route('/')
def index():
    return render_template('index.html')

# -----------------------------
# Admin Login
# -----------------------------
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == "admin" and password == "admin123":
            session['admin'] = username
            return redirect(url_for('admin_dashboard'))
        else:
            return render_template('admin.html', error="Invalid credentials")
    return render_template('admin.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM trains")
    trains = c.fetchall()
    conn.close()
    return render_template('trains.html', trains=trains)

@app.route('/admin/add_train', methods=['POST'])
def add_train():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    number = request.form['number']
    name = request.form['name']
    seats = int(request.form['seats'])
    date = request.form.get('date', '')
    time = request.form.get('time', '')

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO trains (number, name, seats, available, date, time) VALUES (?, ?, ?, ?, ?, ?)", 
                 (number, name, seats, seats, date, time))
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete/<train_no>')
def delete_train(train_no):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM trains WHERE number = ?", (train_no,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/bookings')
def view_all_bookings():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM bookings")
    bookings = c.fetchall()
    conn.close()
    return render_template('bookings.html', bookings=bookings)

# -----------------------------
# Passenger Registration / Login
# -----------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ?", (username,))
        if c.fetchone():
            return render_template('register.html', error="Username already exists.")
        c.execute("INSERT INTO users VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session['username'] = username
            return redirect(url_for('passenger_dashboard'))
        else:
            return render_template('login.html', error="Invalid credentials.")
    return render_template('login.html')

@app.route('/passenger', methods=['GET', 'POST'])
def passenger_dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Handle search
    search_query = request.args.get('search', '').strip()
    if search_query:
        c.execute("SELECT * FROM trains WHERE number LIKE ? OR name LIKE ?", 
                  (f'%{search_query}%', f'%{search_query}%'))
    else:
        # Check if date and time columns exist before ordering
        c.execute("PRAGMA table_info(trains)")
        columns = [column[1] for column in c.fetchall()]
        if 'date' in columns and 'time' in columns:
            c.execute("SELECT * FROM trains ORDER BY date, time")
        else:
            c.execute("SELECT * FROM trains")
    
    trains = c.fetchall()
    conn.close()
    return render_template('passenger.html', trains=trains, username=session['username'], search_query=search_query)

@app.route('/book/<train_no>', methods=['GET', 'POST'])
def book_ticket(train_no):
    if 'username' not in session:
        return redirect(url_for('login'))
    
    username = session['username']
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM trains WHERE number = ?", (train_no,))
    train = c.fetchone()
    conn.close()
    
    if not train:
        flash('Train not found.', 'error')
        return redirect(url_for('passenger_dashboard'))
    
    if request.method == 'POST':
        ac_type = request.form.get('ac_type', 'Non-AC')
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        
        if train[3] > 0:  # Check if seats available
            seat_no = train[2] - train[3] + 1
            c.execute("INSERT INTO bookings (username, train_no, seat_no, ac_type) VALUES (?, ?, ?, ?)", 
                     (username, train_no, seat_no, ac_type))
            c.execute("UPDATE trains SET available = available - 1 WHERE number = ?", (train_no,))
            conn.commit()
            flash('Ticket booked successfully!', 'success')
        else:
            flash('Sorry, no seats available for this train.', 'error')
        conn.close()
        return redirect(url_for('my_bookings'))
    
    # GET request - show booking form
    return render_template('book_form.html', train=train)

@app.route('/my_bookings')
def my_bookings():
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM bookings WHERE username = ?", (username,))
    bookings = c.fetchall()
    conn.close()
    return render_template('bookings.html', bookings=bookings)

@app.route('/cancel_booking/<int:booking_id>')
def cancel_booking(booking_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']
    
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Get booking details before deleting
    c.execute("SELECT train_no, seat_no FROM bookings WHERE id = ? AND username = ?", (booking_id, username))
    booking = c.fetchone()
    
    if booking:
        train_no = booking[0]
        # Delete the booking
        c.execute("DELETE FROM bookings WHERE id = ? AND username = ?", (booking_id, username))
        # Increase available seats
        c.execute("UPDATE trains SET available = available + 1 WHERE number = ?", (train_no,))
        conn.commit()
        flash('Booking cancelled successfully!', 'success')
    else:
        flash('Booking not found or already cancelled.', 'error')
    
    conn.close()
    return redirect(url_for('my_bookings'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# -----------------------------
# Run
# -----------------------------
# if __name__ == "__main__":
#     app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == "__main__":
    # Use PORT env var when deployed (platforms like Render/Heroku set this).
    port = int(os.environ.get("PORT", 5000))
    # Use host 0.0.0.0 so the container accepts external connections.
    debug_mode = os.environ.get("FLASK_DEBUG", "False").lower() in ("1", "true", "yes")
    app.run(host="0.0.0.0", port=port, debug=debug_mode)

