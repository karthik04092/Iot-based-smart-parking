# Smart Parking System

An IoT-based Smart Parking System that runs on a Raspberry Pi, featuring real-time parking slot monitoring using ultrasonic sensors, user management, and a web-based dashboard.

## Features

- Real-time monitoring of 3 parking slots using HC-SR04 ultrasonic sensors
- Automatic slot status updates (free/occupied)
- User registration and authentication
- Admin interface for manual slot management
- QR code-based payment system
- Responsive web dashboard

## Hardware Requirements

- Raspberry Pi (3 or 4 recommended)
- 3× HC-SR04 Ultrasonic Sensors
- Jumper wires
- Breadboard (optional, for prototyping)

## GPIO Pin Configuration

The project uses the following GPIO pins (BCM numbering):

| Slot    | TRIG Pin | ECHO Pin |
|---------|----------|----------|
| Slot 1  | GPIO 17  | GPIO 18  |
| Slot 2  | GPIO 23  | GPIO 24  |
| Slot 3  | GPIO 27  | GPIO 22  |

### Wiring Instructions

For each HC-SR04 sensor:
1. VCC → 5V
2. GND → Ground
3. TRIG → Respective TRIG GPIO pin
4. ECHO → Respective ECHO GPIO pin through a voltage divider:
   - ECHO → 1kΩ resistor → GPIO
   - 2kΩ resistor between GPIO and Ground

## Software Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/smart-parking.git
   cd smart-parking
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Linux/Mac
   # OR
   venv\Scripts\activate     # On Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Initialize the database:
   ```bash
   python
   >>> from database import init_db
   >>> init_db()
   >>> exit()
   ```

5. Start the sensor monitoring script in the background:
   ```bash
   # Linux/Mac:
   nohup python sensor_monitor.py &

   # Windows (PowerShell):
   Start-Process python -ArgumentList "sensor_monitor.py" -WindowStyle Hidden
   ```

6. Run the Flask application:
   ```bash
   python app.py
   ```

7. Access the dashboard:
   - Local: `http://localhost:5000`
   - Network: `http://raspberry-pi-ip:5000`

## Default Admin Account

- Email: admin@parking.com
- Password: admin123

## Usage

1. Sign up as a new user with your details
2. Log in to access the dashboard
3. View real-time parking slot status
4. Book available slots
5. Pay for parking using the QR code
6. Admin can manually free slots if needed

## Development

- The main application is in `app.py`
- Sensor monitoring runs separately in `sensor_monitor.py`
- Database operations are handled in `database.py`
- Frontend assets are in `static/`
- HTML templates are in `templates/`

## Security Notes

1. Change the Flask secret key in `app.py`
2. Update the admin password after first login
3. Enable HTTPS for production use
4. Implement rate limiting for production

## Troubleshooting

1. If sensors aren't working:
   - Check GPIO connections
   - Verify pin numbers in `sensor_monitor.py`
   - Check sensor power supply

2. If web interface is inaccessible:
   - Verify Flask is running
   - Check firewall settings
   - Confirm Raspberry Pi IP address

## License

MIT License