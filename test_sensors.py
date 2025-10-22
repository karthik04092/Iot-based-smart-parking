import RPi.GPIO as GPIO
import time

def test_sensor(trig_pin, echo_pin, sensor_name):
    print(f"\nTesting {sensor_name}...")
    
    # Send trigger pulse
    GPIO.output(trig_pin, True)
    time.sleep(0.00001)
    GPIO.output(trig_pin, False)

    # Wait for echo
    start_time = time.time()
    stop_time = time.time()

    timeout_start = time.time()
    # Wait for echo to start
    while GPIO.input(echo_pin) == 0:
        start_time = time.time()
        if time.time() - timeout_start > 0.1:  # 100ms timeout
            return "No echo received (timeout waiting for echo start)"

    # Wait for echo to end
    while GPIO.input(echo_pin) == 1:
        stop_time = time.time()
        if time.time() - start_time > 0.1:  # 100ms timeout
            return "No echo received (timeout waiting for echo end)"

    # Calculate distance
    time_elapsed = stop_time - start_time
    distance = (time_elapsed * 34300) / 2  # Speed of sound = 343 m/s

    return f"Distance: {distance:.1f} cm"

def main():
    # GPIO Mode (BOARD / BCM)
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    
    # Sensor configurations
    sensors = [
        {'name': 'Sensor 1', 'trig': 17, 'echo': 18},
        {'name': 'Sensor 2', 'trig': 23, 'echo': 24},
        {'name': 'Sensor 3', 'trig': 27, 'echo': 22}
    ]
    
    try:
        # Setup pins
        for sensor in sensors:
            GPIO.setup(sensor['trig'], GPIO.OUT)
            GPIO.setup(sensor['echo'], GPIO.IN)
            GPIO.output(sensor['trig'], False)
            print(f"Initialized {sensor['name']} (TRIG: GPIO{sensor['trig']}, ECHO: GPIO{sensor['echo']})")
        
        print("\nStarting sensor tests...")
        print("Place an object in front of each sensor when prompted.")
        
        while True:
            print("\n" + "="*50)
            print("Testing all sensors...")
            print("="*50)
            
            for sensor in sensors:
                input(f"\nPress Enter to test {sensor['name']}...")
                for i in range(3):  # Test each sensor 3 times
                    result = test_sensor(sensor['trig'], sensor['echo'], sensor['name'])
                    print(f"Test {i+1}: {result}")
                    time.sleep(0.5)
            
            choice = input("\nTest again? (y/n): ")
            if choice.lower() != 'y':
                break
                
    except KeyboardInterrupt:
        print("\nTest stopped by user")
    except Exception as e:
        print(f"\nError occurred: {e}")
    finally:
        GPIO.cleanup()
        print("\nGPIO cleaned up. Test complete.")

if __name__ == "__main__":
    main()