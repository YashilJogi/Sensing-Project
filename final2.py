import time
import board
from adafruit_ina219 import ADCResolution, BusVoltageRange, INA219
import RPi.GPIO as GPIO

# Setup INA219 sensor
i2c_bus = board.I2C()  # uses board.SCL and board.SDA
ina219 = INA219(i2c_bus)

ini=0
# Configure INA219 for better accuracy
ina219.bus_adc_resolution = ADCResolution.ADCRES_12BIT_32S
ina219.shunt_adc_resolution = ADCResolution.ADCRES_12BIT_32S
ina219.bus_voltage_range = BusVoltageRange.RANGE_16V

# Setup GPIO for stepper motor
DIR_PIN = 27     # DIR pin connected to GPIO17
STEP_PIN = 17    # STEP pin connected to GPIO27
ENABLE_PIN = 22  # ENABLE pin connected to GPIO22

# Constants for stepper motor
STEPS_PER_REV = 200   # Number of steps per revolution (for NEMA 17 stepper motor)
DEGREES_PER_STEP = 1.8  # 1.8 degrees per step

# Setup GPIO mode and pins
GPIO.setmode(GPIO.BCM)
GPIO.setup(DIR_PIN, GPIO.OUT)
GPIO.setup(STEP_PIN, GPIO.OUT)
GPIO.setup(ENABLE_PIN, GPIO.OUT)

# Enable the motor driver
GPIO.output(ENABLE_PIN, GPIO.LOW)

def rotate_motor(degrees, direction=0):
    """Rotate the motor by the given number of degrees. Direction 0 is clockwise, 1 is counter-clockwise."""
    steps_to_move = int(degrees / DEGREES_PER_STEP)
    
    GPIO.output(DIR_PIN, GPIO.HIGH if direction == 0 else GPIO.LOW)
    
    for _ in range(steps_to_move):
        GPIO.output(STEP_PIN, GPIO.HIGH)
        time.sleep(0.01)  # Adjust the delay for motor speed
        GPIO.output(STEP_PIN, GPIO.LOW)
        time.sleep(0.01)
        
    
    print(f"Rotated {degrees} degrees {'clockwise' if direction == 0 else 'counterclockwise'}")

def cleanup():
    """Clean up GPIO settings."""
    GPIO.output(ENABLE_PIN, GPIO.HIGH)  # Disable the motor driver
    GPIO.cleanup()

def measure_current():
    """Measure the current using the INA219 sensor."""
    current = ina219.current  # Current in milliamps (mA)
    return current

def find_max_current_angle():
    """Rotate motor 360 degrees and find the angle with the maximum current."""
    max_current = -float('inf')
    best_angle = 0
    global ini
    org=ini
    if ini==0:
        ini=1
    else:
        ini=0

    for angle in range(0, 360, 10):  # Rotate in 5 degree increments
        rotate_motor(10,org)  # Rotate 5 degrees at a time
        current = measure_current()
        print(f"Angle: {angle}°, Current: {current} mA")
        
        if current > max_current:
            max_current = current
            best_angle = angle
    
    return best_angle, max_current

def main():
    try:
        # Step 1: Measure the initial current
        initial_current = measure_current()
        print(f"Initial current: {initial_current} mA")
        flag = True
        # Step 2: Continuously monitor the current
        while True:
            current = measure_current()
            print(f"Current: {current} mA", end="\r")  # Update current on the same line
            
            # Step 3: Check for 20% drop in current
            if current <= initial_current * 0.8 or flag:
               # print(f"\n Rotating motor 360 degrees...")

                # rotate_motor(360, direction=0)  # Rotate 360 degrees clockwise
                
                # Step 4: Find the angle with maximum current
                best_angle, max_current = find_max_current_angle()
                print(f"Best angle with maximum current: {best_angle}° with {max_current} mA")
                
                if best_angle > 180:
                    rotate_motor(360-best_angle, ini)
                else:
                    rotate_motor(best_angle, ini-1)

                
                if flag:
                    flag = False

                initial_current = measure_current()
                time.sleep(2)
                

                # Step 5: Reset the initial current for future comparisons
                
                
            
            time.sleep(2)  # Update every second

    except KeyboardInterrupt:
        print("Program interrupted")
    
    finally:
        cleanup()

if __name__ == "__main__":
    main()
