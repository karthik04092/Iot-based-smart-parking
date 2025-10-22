import RPi.GPIO as GPIO
import time
import requests
import json
from datetime import datetime


# Server configuration
SERVER_URL = "http://your-computer-ip:5000"  # Replace with your computer's IP
UPDATE_ENDPOINT = f"{SERVER_URL}/api/update_slots"
# Update these configuration values
SERVER_URL = "http://192.168.55.103:5000"  # Your computer's IP address
UPDATE_ENDPOINT = f"{SERVER_URL}/api/update_slots"

# GPIO pin configuration for 3 parking slots with IR sensors
SLOTS = [
    {'name': 'Slot 1', 'pin': 17},  # Previously TRIG 17, now using single pin
    {'name': 'Slot 2', 'pin': 23},  # Previously TRIG 23
    {'name': 'Slot 3', 'pin': 27}   # Previously TRIG 27
]

def setup_gpio():
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    
    # Setup GPIO pins for all slots
    for slot in SLOTS:
        GPIO.setup(slot['pin'], GPIO.IN)  # Set as input for IR sensor

def check_slot(pin):
    """
    Read IR sensor value
    Returns True if car is detected (sensor detects object)
    Returns False if no car is detected
    Note: Depending on your IR sensor model, you might need to invert this logic
    """
    return not GPIO.input(pin)  # Invert if your sensor gives opposite logic
@app.route('/api/update_slots', methods=['POST'])
def update_slots():
    try:
        data = request.get_json()
        if not data or 'slots' not in data:
            return jsonify({'error': 'Invalid data'}), 400

        conn = get_db()
        c = conn.cursor()

        for slot_update in data['slots']:
            slot_id = slot_update['slot_id']
            status = slot_update['status']
            timestamp = slot_update.get('timestamp')

            # Update the slot status in the database
            c.execute(
                "UPDATE slots SET status=?, last_updated=? WHERE id=?",
                (status, timestamp, slot_id)
            )

        conn.commit()
        return jsonify({'success': True}), 200

    except Exception as e:
        print(f"Error updating slots: {e}")
        return jsonify({'error': str(e)}), 500

def send_update_to_server(slot_updates):
    try:
        headers = {'Content-Type': 'application/json'}
        response = requests.post(UPDATE_ENDPOINT, json=slot_updates, headers=headers)
        
        if response.status_code == 200:
            print(f"Successfully sent updates to server: {slot_updates}")
            return True
        else:
            print(f"Failed to send updates. Status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"Connection error: Could not connect to {SERVER_URL}")
        return False
    except Exception as e:
        print(f"Error sending updates to server: {e}")
        return False

def monitor_slots():
    print("Starting parking slot monitoring with IR sensors...")
    setup_gpio()
    
    # Keep track of last known states
    slot_states = {i+1: False for i in range(len(SLOTS))}

    try:
        while True:
            slot_updates = []
            for i, slot in enumerate(SLOTS):
                car_detected = check_slot(slot['pin'])
                slot_id = i + 1
                
                # If state has changed, update and notify
                if car_detected != slot_states[slot_id]:
                    slot_states[slot_id] = car_detected
                    status = "occupied" if car_detected else "free"
                    print(f"{slot['name']}: {status}")
                    
                    # Prepare update for server
                    slot_updates.append({
                        'slot_id': slot_id,
                        'status': status,
                        'timestamp': datetime.now().isoformat()
                    })
            
            # Send updates to server if we have any changes
            if slot_updates:
                update_data = {'slots': slot_updates}
                if not send_update_to_server(update_data):
                    print("Failed to send updates, will retry on next change...")
                    
            time.sleep(0.5)  # Check every 500ms

    except KeyboardInterrupt:
        print("\nStopping monitoring...")
        GPIO.cleanup()
    except Exception as e:
        print(f"Error occurred: {e}")
        GPIO.cleanup()

def test_sensors():
    print("Starting IR sensor test mode...")
    setup_gpio()
    
    try:
        while True:
            print("\nCurrent sensor readings:")
            print("=" * 30)
            
            for slot in SLOTS:
                car_detected = check_slot(slot['pin'])
                status = "Object Detected" if car_detected else "No Object"
                print(f"{slot['name']} (GPIO {slot['pin']}): {status}")
            
            print("\nPress Ctrl+C to exit")
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nTest ended by user")
        GPIO.cleanup()
    except Exception as e:
        print(f"Error occurred: {e}")
        GPIO.cleanup()

if __name__ == '__main__':
    choice = input("Enter 't' for test mode or 'm' for monitor mode: ")
    if choice.lower() == 't':
        test_sensors()
    else:
        monitor_slots()