import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

def init_db():
    conn = sqlite3.connect('smart_parking.db')
    c = conn.cursor()

    # Create users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                (id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                mobile TEXT NOT NULL,
                vehicle_number TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                is_admin INTEGER DEFAULT 0)''')

    # Create parking_slots table
    c.execute('''CREATE TABLE IF NOT EXISTS parking_slots
                (id INTEGER PRIMARY KEY AUTOINCREMENT,
                status TEXT DEFAULT 'free',
                user_id INTEGER,
                start_time TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id))''')

    # Create initial parking slots if they don't exist
    c.execute('SELECT COUNT(*) FROM parking_slots')
    if c.fetchone()[0] == 0:
        for _ in range(3):  # Create 3 parking slots
            c.execute('INSERT INTO parking_slots (status) VALUES (?)', ('free',))

    # Create admin user if it doesn't exist
    c.execute('SELECT * FROM users WHERE email = ?', ('admin@parking.com',))
    if not c.fetchone():
        admin_password_hash = generate_password_hash('admin123')
        c.execute('''INSERT INTO users 
                    (name, email, mobile, vehicle_number, password_hash, is_admin)
                    VALUES (?, ?, ?, ?, ?, ?)''',
                    ('Admin', 'admin@parking.com', '1234567890', 'ADMIN001', 
                    admin_password_hash, 1))

    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect('smart_parking.db')
    conn.row_factory = sqlite3.Row
    return conn

def register_user(name, email, mobile, vehicle_number, password):
    try:
        conn = get_db()
        c = conn.cursor()
        password_hash = generate_password_hash(password)
        c.execute('''INSERT INTO users 
                    (name, email, mobile, vehicle_number, password_hash)
                    VALUES (?, ?, ?, ?, ?)''',
                    (name, email, mobile, vehicle_number, password_hash))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def verify_user(email, password):
    conn = get_db()
    c = conn.cursor()
    user = c.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()
    
    if user and check_password_hash(user['password_hash'], password):
        return dict(user)
    return None

def get_slot_status():
    conn = get_db()
    c = conn.cursor()
    slots = c.execute('''SELECT s.*, u.name, u.vehicle_number 
                        FROM parking_slots s 
                        LEFT JOIN users u ON s.user_id = u.id''').fetchall()
    conn.close()
    return [dict(slot) for slot in slots]

def update_slot_status(slot_id, status, user_id=None):
    conn = get_db()
    c = conn.cursor()
    try:
        # First check if slot exists
        slot = c.execute('SELECT * FROM parking_slots WHERE id = ?', (slot_id,)).fetchone()
        if not slot:
            print(f"Slot {slot_id} not found")
            return False
            
        print(f"Updating slot {slot_id} to status: {status}")
        if status == 'booked' and user_id:
            c.execute('''UPDATE parking_slots 
                        SET status = ?, user_id = ?, start_time = ?
                        WHERE id = ?''',
                        (status, user_id, datetime.now(), slot_id))
        else:
            # For free or occupied status
            c.execute('''UPDATE parking_slots 
                        SET status = ?, user_id = NULL, start_time = NULL
                        WHERE id = ?''', (status, slot_id))
        
        conn.commit()
        print(f"Slot {slot_id} updated successfully")
        return True
    except Exception as e:
        print(f"Error updating slot: {e}")
        return False
    finally:
        conn.close()

def calculate_parking_fee(slot_id):
    conn = get_db()
    c = conn.cursor()
    slot = c.execute('''SELECT start_time FROM parking_slots
                        WHERE id = ?''', (slot_id,)).fetchone()
    conn.close()

    if slot['start_time']:
        start_time = datetime.strptime(slot['start_time'], '%Y-%m-%d %H:%M:%S.%f')
        duration = (datetime.now() - start_time).total_seconds() / 60  # minutes
        return round(duration * 2)  # ₹2 per minute
def init_db():
    conn = get_db()
    c = conn.cursor()
    
    # Update slots table with sensor data fields
    c.execute('''
        CREATE TABLE IF NOT EXISTS slots (
            id INTEGER PRIMARY KEY,
            status TEXT DEFAULT 'free',
            booked_by INTEGER,
            vehicle_number TEXT,
            booking_time TIMESTAMP,
            last_updated TIMESTAMP,
            sensor_distance REAL,
            FOREIGN KEY (booked_by) REFERENCES users (id)
        )
    ''')
    
    # Initialize slots if they don't exist
    c.execute('SELECT COUNT(*) FROM slots')
    if c.fetchone()[0] == 0:
        for i in range(3):
            c.execute('INSERT INTO slots (id, status) VALUES (?, ?)', (i+1, 'free'))
    
    conn.commit()

    return 0