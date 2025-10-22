import RPi.GPIO as GPIO
import time
import requests
import json
from datetime import datetime

# Configuration
SERVER_URL = "http://your-computer-ip:5000"  # Replace with your computer's IP address
UPDATE_ENDPOINT = f"{SERVER_URL}/api/update_slots"

# GPIO pin configuration for 3 parking slots
SLOTS = [
    {'name': 'Slot 1', 'trig': 17, 'echo': 18},
    {'name': 'Slot 2', 'trig': 23, 'echo': 24},
    {'name': 'Slot 3', 'trig': 27, 'echo': 22}
]

def setup_gpio():
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    
    # Setup GPIO pins for all slots
    for slot in SLOTS:
        GPIO.setup(slot['trig'], GPIO.OUT)
        GPIO.setup(slot['echo'], GPIO.IN)
        GPIO.output(slot['trig'], False)

def measure_distance(trig_pin, echo_pin):
    # Send 10us pulse to trigger
    GPIO.output(trig_pin, True)
    time.sleep(0.00001)
    GPIO.output(trig_pin, False)

    start_time = time.time()
    stop_time = time.time()

    # Save start time
    while GPIO.input(echo_pin) == 0:
        start_time = time.time()
        if time.time() - stop_time > 0.1:  # Timeout after 100ms
            return None

    # Save time of arrival
    while GPIO.input(echo_pin) == 1:
        stop_time = time.time()
        if stop_time - start_time > 0.1:  # Timeout after 100ms
            return None

    # Calculate distance
    time_elapsed = stop_time - start_time
    distance = (time_elapsed * 34300) / 2  # Speed of sound = 343 m/s

    return distance

def send_update_to_server(slot_updates):
    try:
        response = requests.post(UPDATE_ENDPOINT, json=slot_updates)
        if response.status_code == 200:
            print(f"Successfully sent updates to server: {slot_updates}")
        else:
            print(f"Failed to send updates. Status code: {response.status_code}")
    except Exception as e:
        print(f"Error sending updates to server: {e}")

def monitor_slots():
    print("Starting parking slot monitoring...")
    setup_gpio()

    try:
        while True:
            slot_updates = []
            
            for i, slot in enumerate(SLOTS):
                distance = measure_distance(slot['trig'], slot['echo'])
                
                if distance is not None:
                    # Determine slot status based on distance
                    status = 'occupied' if distance < 10 else 'free'
                    
                    slot_updates.append({
                        'slot_id': i + 1,
                        'status': status,
                        'distance': round(distance, 1),
                        'timestamp': datetime.now().isoformat()
                    })
                    
                    print(f"{slot['name']}: {status.capitalize()} (Distance: {distance:.1f}cm)")
            
            # Send updates to server if we have any
            if slot_updates:
                send_update_to_server({'slots': slot_updates})
            
            time.sleep(1)  # Check every second

    except KeyboardInterrupt:
        print("\nStopping monitoring...")
        GPIO.cleanup()
    except Exception as e:
        print(f"Error occurred: {e}")
        GPIO.cleanup()

if __name__ == '__main__':
    monitor_slots()