import RPi.GPIO as GPIO
import time

def test_single_sensor(pin, sensor_name):
    print(f"\n=== Testing {sensor_name} on GPIO {pin} ===")
    print(f"Reading sensor state for 5 seconds...")
    
    try:
        # Read sensor multiple times
        for i in range(10):
            state = GPIO.input(pin)
            status = "No object detected" if state else "Object detected"
            print(f"Reading {i+1}: Pin state = {state} ({status})")
            time.sleep(0.5)
            
    except Exception as e:
        print(f"Error testing {sensor_name}: {str(e)}")
        return False
    
    return True

def diagnostic_test():
    # Set up GPIO
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    
    # Test configuration
    sensors = [
        {'name': 'Slot 1', 'pin': 17},
        {'name': 'Slot 2', 'pin': 23},
        {'name': 'Slot 3', 'pin': 27}
    ]
    
    try:
        # Setup and test each sensor
        for sensor in sensors:
            pin = sensor['pin']
            name = sensor['name']
            
            print(f"\nSetting up {name} on GPIO {pin}")
            GPIO.setup(pin, GPIO.IN)
            
            print(f"Initial state: {GPIO.input(pin)}")
            
            input(f"\nPress Enter to test {name}, make sure to wave your hand in front of the sensor...")
            test_single_sensor(pin, name)
            
            print("\nTest complete for this sensor.")
            print("=" * 50)
        
    except Exception as e:
        print(f"Error during testing: {str(e)}")
    finally:
        GPIO.cleanup()
        print("\nGPIO cleanup completed")

def voltage_test():
    print("\n=== Testing GPIO Voltage Levels ===")
    print("Note: This is a logical test only. Use a multimeter for actual voltage measurements.")
    
    try:
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        
        test_pins = [17, 23, 27]  # Pins for slots 1, 2, and 3
        
        for pin in test_pins:
            GPIO.setup(pin, GPIO.IN)
            state = GPIO.input(pin)
            print(f"\nGPIO {pin}:")
            print(f"Current logical state: {state}")
            print(f"Expected voltage: {'3.3V' if state else '0V'}")
            
    except Exception as e:
        print(f"Error during voltage test: {str(e)}")
    finally:
        GPIO.cleanup()

if __name__ == "__main__":
    while True:
        print("\nIR Sensor Diagnostic Tool")
        print("1. Run full diagnostic test")
        print("2. Test voltage levels")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ")
        
        if choice == '1':
            diagnostic_test()
        elif choice == '2':
            voltage_test()
        elif choice == '3':
            break
        else:
            print("Invalid choice. Please try again.")