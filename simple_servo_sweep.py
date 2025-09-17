#!/usr/bin/env python3
"""
Simple Servo Sweep Script for OSoyoo PWM HAT v1
Exactly as requested: 0° → 180° → 0° with 2-second delays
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
    print("Installing required libraries...")
    import subprocess
    subprocess.run(["pip3", "install", "adafruit-circuitpython-pca9685", "adafruit-circuitpython-motor"])
    import board
    import busio
    from adafruit_pca9685 import PCA9685
    from adafruit_motor import servo

# Global variables
pca = None
my_servo = None
running = True

def cleanup():
    """Clean shutdown"""
    global pca, my_servo
    try:
        if my_servo:
            my_servo.angle = 90  # Safe position
            time.sleep(0.5)
        if pca:
            pca.deinit()
        print("\n✓ Servo stopped and cleaned up")
    except:
        pass

def signal_handler(sig, frame):
    """Handle Ctrl+C"""
    global running
    running = False
    cleanup()
    sys.exit(0)

def main():
    global pca, my_servo, running
    
    print("Simple Servo Sweep - OSoyoo PWM HAT v1")
    print("=====================================")
    print("Pattern: 0° → 180° → 0° (2-second delays)")
    print("Press Ctrl+C to stop\n")
    
    # Setup signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        # Initialize I2C and PCA9685
        i2c = busio.I2C(board.SCL, board.SDA)
        pca = PCA9685(i2c)
        pca.frequency = 50
        
        # Initialize servo on channel 0
        my_servo = servo.Servo(pca.channels[0])
        
        print("✓ Servo initialized on channel 0")
        
        # Initialize to 0 degrees
        print("🚀 Moving to initial position (0°)...")
        my_servo.angle = 0
        time.sleep(1)
        
        # Main sweep loop
        cycle = 1
        while running:
            print(f"\n--- Cycle {cycle} ---")
            
            # Move to 0°
            print("Moving to 0°")
            my_servo.angle = 0
            time.sleep(2)  # 2-second delay
            
            # Move to 180°
            print("Moving to 180°")
            my_servo.angle = 180
            time.sleep(2)  # 2-second delay
            
            cycle += 1
            
    except Exception as e:
        print(f"Error: {e}")
        print("\nTroubleshooting:")
        print("1. Check I2C is enabled: sudo raspi-config")
        print("2. Verify HAT is properly connected")
        print("3. Check servo is connected to channel 0")
        print("4. Ensure external power supply for servo")
    finally:
        cleanup()

if __name__ == "__main__":
    main()
