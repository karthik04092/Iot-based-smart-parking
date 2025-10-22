from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from functools import wraps
import qrcode
import io
import base64
from database import (
    init_db, register_user, verify_user, get_slot_status,
    update_slot_status, calculate_parking_fee,get_db
)

app = Flask(__name__)
app.secret_key = 'bfe606458625da88df1df6281eb0a978'  # Change this to a secure secret key

# Initialize database
init_db()

# Login decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'is_admin' not in session or not session['is_admin']:
            flash('Admin access required')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        mobile = request.form.get('mobile')
        vehicle_number = request.form.get('vehicle_number')
        password = request.form.get('password')
        
        if register_user(name, email, mobile, vehicle_number, password):
            flash('Registration successful! Please login.')
            return redirect(url_for('login'))
        else:
            flash('Email already registered')
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = verify_user(email, password)
        if user:
            session['user_id'] = user['id']
            session['name'] = user['name']
            session['is_admin'] = user['is_admin']
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    slots = get_slot_status()
    return render_template('dashboard.html', slots=slots)

@app.route('/api/slots')
@login_required
def get_slots():
    return jsonify(get_slot_status())

@app.route('/book/<int:slot_id>')
@login_required
def book_slot(slot_id):
    slots = get_slot_status()
    slot = next((s for s in slots if s['id'] == slot_id), None)
    
    if slot and slot['status'] == 'free':
        update_slot_status(slot_id, 'booked', session['user_id'])
        flash(f'Slot {slot_id} booked successfully!')
    else:
        flash('Slot is not available')
    
    return redirect(url_for('dashboard'))

@app.route('/pay/<int:slot_id>')
@login_required
def pay_slot(slot_id):
    amount = calculate_parking_fee(slot_id)
    
    # Generate QR code for payment with UPI details
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    upi_url = f"upi://pay?pa=9000119395@axl&pn=KARTHIK&am={amount}&tn=Parking_Slot_{slot_id}"
    qr.add_data(upi_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_str = base64.b64encode(img_buffer.getvalue()).decode()
    
    return render_template('payment.html', 
                         amount=amount, 
                         slot_id=slot_id, 
                         qr_code=img_str)

@app.route('/free/<int:slot_id>', methods=['GET', 'POST'])
@admin_required
def free_slot(slot_id):
    if request.method == 'POST':
        print(f"Admin freeing slot {slot_id}")
        print(f"Admin status: {session.get('is_admin')}")
        slots = get_slot_status()
        slot = next((s for s in slots if s['id'] == slot_id), None)
        
        if slot:
            print(f"Current slot status: {slot['status']}")
            if slot['status'] != 'free':
                update_slot_status(slot_id, 'free')
                flash(f'Slot {slot_id} has been freed successfully')
            else:
                flash('Slot is already free')
        else:
            flash('Invalid slot ID')
    else:
        flash('Invalid request method. Use POST to free slots.')
    
    return redirect(url_for('dashboard'))
# Add this new endpoint for sensor updates
@app.route('/api/update_slots', methods=['POST'])
def update_slots():
    try:
        data = request.get_json()
        if not data or 'slots' not in data:
            return jsonify({'error': 'Invalid data format'}), 400
        
        conn = get_db()
        c = conn.cursor()
        
        for slot_update in data['slots']:
            slot_id = slot_update['slot_id']
            status = slot_update['status']
            distance = slot_update.get('distance')
            timestamp = slot_update.get('timestamp')
            
            c.execute('''
                UPDATE slots 
                SET status = ?, 
                    last_updated = ?,
                    sensor_distance = ?
                WHERE id = ?
            ''', (status, timestamp, distance, slot_id))
        
        conn.commit()
        return jsonify({'message': 'Slots updated successfully'}), 200
        
    except Exception as e:
        print(f"Error updating slots: {e}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)