#!/usr/bin/env python3
"""
Servo Control Script for OSoyoo PWM HAT v1
Uses PCA9685 PWM controller via I2C

Hardware Setup:
- OSoyoo PWM HAT v1 connected to Raspberry Pi
- Servo connected to PWM channel 0 (default)
- Power: External 5V power supply recommended for servo

Movement Pattern:
- Initialize servo at position 0°
- Move from 0° to 180° with 2-second delay
- Move back from 180° to 0° with 2-second delay
- Repeat continuously
"""

import time
import signal
import sys
try:
    import board
    import busio
    from adafruit_pca9685 import PCA9685
    from adafruit_motor import servo
except ImportError:
    print("Required libraries not installed. Installing...")
    import subprocess
    subprocess.run(["pip3", "install", "adafruit-circuitpython-pca9685", "adafruit-circuitpython-motor"])
    import board
    import busio
    from adafruit_pca9685 import PCA9685
    from adafruit_motor import servo

class ServoController:
    def __init__(self, servo_channel=0, min_pulse=500, max_pulse=2500):
        """
        Initialize servo controller for OSoyoo PWM HAT v1
        
        Args:
            servo_channel (int): PWM channel (0-15) where servo is connected
            min_pulse (int): Minimum pulse width in microseconds (usually 500-1000)
            max_pulse (int): Maximum pulse width in microseconds (usually 2000-2500)
        """
        self.servo_channel = servo_channel
        self.running = True
        
        try:
            # Initialize I2C bus
            self.i2c = busio.I2C(board.SCL, board.SDA)
            
            # Initialize PCA9685 PWM controller
            self.pca = PCA9685(self.i2c)
            self.pca.frequency = 50  # 50Hz for servo control
            
            # Initialize servo
            self.servo = servo.Servo(
                self.pca.channels[servo_channel],
                min_pulse=min_pulse,
                max_pulse=max_pulse
            )
            
            print(f"✓ Servo controller initialized on channel {servo_channel}")
            print(f"  PWM Frequency: {self.pca.frequency}Hz")
            print(f"  Pulse range: {min_pulse}-{max_pulse}μs")
            
        except Exception as e:
            print(f"✗ Failed to initialize servo controller: {e}")
            print("Make sure:")
            print("  1. OSoyoo PWM HAT is properly connected")
            print("  2. I2C is enabled (sudo raspi-config)")
            print("  3. Servo is connected to the correct channel")
            sys.exit(1)
    
    def move_to_angle(self, angle, duration=0.5):
        """
        Move servo to specific angle
        
        Args:
            angle (float): Target angle in degrees (0-180)
            duration (float): Time to reach position in seconds
        """
        if not 0 <= angle <= 180:
            print(f"Warning: Angle {angle}° out of range (0-180°)")
            angle = max(0, min(180, angle))
        
        try:
            self.servo.angle = angle
            print(f"Moving to {angle:3.0f}°")
            time.sleep(duration)
        except Exception as e:
            print(f"Error moving servo: {e}")
    
    def sweep_pattern(self, delay=2.0):
        """
        Execute the requested sweep pattern: 0° → 180° → 0°
        
        Args:
            delay (float): Delay in seconds between positions
        """
        print("\n🔄 Starting sweep pattern: 0° → 180° → 0°")
        print(f"   Delay between positions: {delay} seconds")
        print("   Press Ctrl+C to stop\n")
        
        cycle_count = 0
        
        try:
            while self.running:
                cycle_count += 1
                print(f"--- Cycle {cycle_count} ---")
                
                # Move to 0 degrees
                self.move_to_angle(0, 0.5)
                time.sleep(delay)
                
                # Move to 180 degrees  
                self.move_to_angle(180, 0.5)
                time.sleep(delay)
                
        except KeyboardInterrupt:
            print(f"\n🛑 Sweep stopped after {cycle_count} cycles")
    
    def calibration_mode(self):
        """
        Interactive calibration mode to test servo range
        """
        print("\n🔧 Servo Calibration Mode")
        print("Commands:")
        print("  0-180: Move to specific angle")
        print("  'q': Quit calibration")
        print("  'center': Move to 90°")
        print("  'sweep': Test full sweep")
        
        while True:
            try:
                cmd = input("\nEnter command: ").strip().lower()
                
                if cmd == 'q':
                    break
                elif cmd == 'center':
                    self.move_to_angle(90)
                elif cmd == 'sweep':
                    print("Testing sweep...")
                    for angle in [0, 45, 90, 135, 180, 90, 0]:
                        self.move_to_angle(angle, 0.8)
                        time.sleep(0.5)
                elif cmd.isdigit():
                    angle = int(cmd)
                    self.move_to_angle(angle)
                else:
                    print("Invalid command")
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
    
    def cleanup(self):
        """Clean up resources"""
        try:
            # Move servo to safe position (90 degrees)
            self.servo.angle = 90
            time.sleep(0.5)
            
            # Deinitialize PCA9685
            self.pca.deinit()
            print("✓ Servo controller cleaned up")
        except:
            pass

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print("\n🛑 Shutting down...")
    global controller
    controller.running = False
    controller.cleanup()
    sys.exit(0)

def main():
    """Main function"""
    global controller
    
    print("OSoyoo PWM HAT v1 - Servo Controller")
    print("===================================")
    
    # Setup signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    # Initialize servo controller
    # Default: Channel 0, standard servo pulse range
    controller = ServoController(
        servo_channel=0,     # PWM channel where servo is connected
        min_pulse=500,       # Minimum pulse width (μs)
        max_pulse=2500       # Maximum pulse width (μs)
    )
    
    try:
        # Initialize servo position
        print("\n🚀 Initializing servo to 0°...")
        controller.move_to_angle(0, 1.0)
        time.sleep(1)
        
        # Ask user for mode
        print("\nSelect mode:")
        print("1. Auto sweep (0° → 180° → repeat)")
        print("2. Calibration mode (manual control)")
        
        choice = input("Enter choice (1 or 2): ").strip()
        
        if choice == "1":
            controller.sweep_pattern(delay=2.0)
        elif choice == "2":
            controller.calibration_mode()
        else:
            print("Starting auto sweep mode...")
            controller.sweep_pattern(delay=2.0)
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        controller.cleanup()

if __name__ == "__main__":
    main()
