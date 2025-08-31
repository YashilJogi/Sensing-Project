import time
import board
from adafruit_ina219 import ADCResolution, BusVoltageRange, INA219

# Initialize I2C bus
i2c_bus = board.I2C()  # uses board.SCL and board.SDA

# Initialize INA219 sensor
ina219 = INA219(i2c_bus)

# Configure INA219 for better accuracy
ina219.bus_adc_resolution = ADCResolution.ADCRES_12BIT_32S
ina219.shunt_adc_resolution = ADCResolution.ADCRES_12BIT_32S
ina219.bus_voltage_range = BusVoltageRange.RANGE_16V

# Measurement loop
while True:
    # Read voltage, current, and power
    bus_voltage = ina219.bus_voltage  # Voltage on V- (load side)
    shunt_voltage = ina219.shunt_voltage  # Voltage across the shunt resistor
    current = ina219.current  # Current in milliamps (mA)
    power = ina219.power  # Power in milliwatts (mW)

    # Calculate actual values:
    load_voltage = bus_voltage + shunt_voltage  # Total voltage from solar panel or PSU
    current_in_amps = current / 1000.0  # Convert current from mA to A
    power_in_watts = power / 1000.0  # Convert power from mW to W

    # Print the current, voltage, and power on the same line, updating every 2 seconds
    print(f"Voltage: {load_voltage:6.3f} V | Current: {current_in_amps:7.4f} A | Power: {power_in_watts:6.3f} W", end="\r")

    # Check for internal math overflow (e.g., ADC overflow)
    if ina219.overflow:
        print("WARNING: Internal Math Overflow Detected!")
    
    # Wait before taking the next reading
    time.sleep(0.5 )

