import time
import RPi.GPIO as GPIO

# GPIO pin setup
DIR_PIN = 27     # DIR pin connected to GPIO17
STEP_PIN = 17    # STEP pin connected to GPIO27
ENABLE_PIN = 22  # ENABLE pin connected to GPIO22

# Constants
STEPS_PER_REV = 200   # Number of steps per revolution (for NEMA 17 stepper motor, usually 200 steps)
DEGREES_PER_STEP = 1.8  # 1.8 degrees per step for a typical NEMA 17 stepper motor

# Setup GPIO mode and pins
GPIO.setmode(GPIO.BCM)
GPIO.setup(DIR_PIN, GPIO.OUT)
GPIO.setup(STEP_PIN, GPIO.OUT)
GPIO.setup(ENABLE_PIN, GPIO.OUT)

# Enable the motor driver
GPIO.output(ENABLE_PIN, GPIO.LOW)

def rotate_motor(degrees, direction=0):
    """Rotate the motor by the given number of degrees. Direction 0 is clockwise, 1 is counter-clockwise."""
    
    # Calculate the number of steps to rotate based on the degrees input
    steps_to_move = int(degrees / DEGREES_PER_STEP)
    
    # Set direction based on input (0 for clockwise, 1 for counterclockwise)
    GPIO.output(DIR_PIN, GPIO.HIGH if direction == 0 else GPIO.LOW)
    
    # Rotate the motor
    for _ in range(steps_to_move):
        GPIO.output(STEP_PIN, GPIO.HIGH)  # Send a pulse to STEP pin
        time.sleep(0.01)                 # Delay for step time (adjust for motor speed)
        GPIO.output(STEP_PIN, GPIO.LOW)   # Reset STEP pin
        time.sleep(0.01)
        print(_)                 # Delay for step time
    
    print(f"Rotated {degrees} degrees {'clockwise' if direction == 0 else 'counterclockwise'}")

def cleanup():
    """Clean up GPIO settings."""
    GPIO.output(ENABLE_PIN, GPIO.HIGH)  # Disable the motor driver
    GPIO.cleanup()  # Reset all GPIO pins to their default state

if __name__ == "__main__":
    try:
        # Input from user for rotation
        degrees = float(input("Enter the number of degrees to rotate: "))
        direction = int(input("Enter direction (0 for clockwise, 1 for counterclockwise): "))
        
        rotate_motor(degrees, direction)
    
    except KeyboardInterrupt:
        print("Program interrupted")
    
    finally:
        cleanup()
