# Servo Control for OSoyoo PWM HAT v1

Scripts to control servos connected to the OSoyoo PWM HAT v1 on Raspberry Pi.

## Hardware Setup

### OSoyoo PWM HAT v1
- Uses PCA9685 PWM controller
- I2C communication
- 16 PWM channels (0-15)
- 50Hz PWM frequency for servos

### Connections
- **HAT to Pi**: Connects via GPIO header
- **Servo to HAT**: 
  - Signal: PWM Channel 0 (default)
  - Power: 5V (external power recommended)
  - Ground: GND

### Power Requirements
- **Pi Power**: Standard 5V/3A for Raspberry Pi
- **Servo Power**: External 5V power supply recommended for servos
- Connect servo power to HAT's power terminals

## Software Setup

### 1. Enable I2C
```bash
sudo raspi-config
# Navigate to: Interface Options → I2C → Enable
```

### 2. Install Libraries
```bash
pip3 install -r requirements.txt
```

Or manually:
```bash
pip3 install adafruit-circuitpython-pca9685 adafruit-circuitpython-motor
```

### 3. Test I2C Connection
```bash
sudo i2cdetect -y 1
```
You should see the PCA9685 at address `0x40`.

## Scripts

### `simple_servo_sweep.py` - **Main Script**
Exactly as requested:
- Initialize servo at 0°
- Move 0° → 180° → 0°
- 2-second delay between positions
- Continuous loop

```bash
python3 simple_servo_sweep.py
```

### `servo_control.py` - **Advanced Control**
Full-featured servo controller with:
- Interactive calibration mode
- Custom movement patterns
- Error handling and diagnostics
- Multiple servo support

```bash
python3 servo_control.py
```

## Usage Examples

### Basic Sweep (Your Request)
```bash
python3 simple_servo_sweep.py
```
Output:
```
Simple Servo Sweep - OSoyoo PWM HAT v1
=====================================
Pattern: 0° → 180° → 0° (2-second delays)
Press Ctrl+C to stop

✓ Servo initialized on channel 0
🚀 Moving to initial position (0°)...

--- Cycle 1 ---
Moving to 0°
Moving to 180°

--- Cycle 2 ---
Moving to 0°
Moving to 180°
...
```

### Advanced Control
```bash
python3 servo_control.py
```

## Troubleshooting

### Common Issues

1. **"No I2C device found"**
   - Enable I2C: `sudo raspi-config`
   - Check connections
   - Verify HAT is properly seated

2. **"Permission denied"**
   - Run with sudo: `sudo python3 script.py`
   - Add user to i2c group: `sudo usermod -a -G i2c $USER`

3. **Servo not moving**
   - Check servo power supply (external 5V recommended)
   - Verify servo is connected to correct channel
   - Test with different servo

4. **Import errors**
   - Install libraries: `pip3 install -r requirements.txt`
   - Update pip: `pip3 install --upgrade pip`

### Hardware Verification

Check I2C devices:
```bash
sudo i2cdetect -y 1
```

Expected output (PCA9685 at 0x40):
```
     0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f
00:          -- -- -- -- -- -- -- -- -- -- -- -- -- 
10: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
20: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
30: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
40: 40 -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
50: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
60: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
70: -- -- -- -- -- -- -- --
```

## Configuration

### Servo Channels
- Change channel in script: `servo_channel=N` (0-15)
- Multiple servos: Create multiple servo objects

### Pulse Width Tuning
Standard servo: 500-2500μs
```python
servo.Servo(channel, min_pulse=500, max_pulse=2500)
```

Micro servo: 1000-2000μs  
```python
servo.Servo(channel, min_pulse=1000, max_pulse=2000)
```

## Technical Details

- **PWM Frequency**: 50Hz (standard for servos)
- **Resolution**: 12-bit (4096 steps)
- **Channels**: 16 independent PWM outputs
- **I2C Address**: 0x40 (default)
- **Control Range**: 0° to 180° (typical servo)

## Safety Notes

- Always connect external power for servos
- Initialize servo to safe position on startup
- Clean shutdown moves servo to 90° (center)
- Use appropriate current rating for power supply
