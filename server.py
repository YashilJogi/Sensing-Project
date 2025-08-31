import asyncio
import websockets
import json
import socket
import time
import board
from adafruit_ina219 import ADCResolution, BusVoltageRange, INA219

def get_data():
    i2c_bus = board.I2C()
    ina219 = INA219(i2c_bus)
    ina219.bus_adc_resolution = ADCResolution.ADCRES_12BIT_32S
    ina219.shunt_adc_resolution = ADCResolution.ADCRES_12BIT_32S
    ina219.bus_voltage_range = BusVoltageRange.RANGE_16V
    bus_voltage = ina219.bus_voltage  # Voltage on V- (load side)
    shunt_voltage = ina219.shunt_voltage  # Voltage across the shunt resistor
    current = ina219.current  # Current in milliamps (mA)
    power = ina219.power  # Power in milliwatts (mW)

    # Calculate actual values:
    load_voltage = bus_voltage + shunt_voltage
    voltage = load_voltage * 1000
    curr_time = time.strftime("%H:%M:%S", time.localtime())
    return [curr_time, current, voltage, power]

async def send_time_signal(websocket):
    print(f"New connection: {websocket.remote_address}")
    try:
        while True:
            data = get_data()
            print(data)
            await websocket.send(json.dumps(data))
            await asyncio.sleep(1)
    except websockets.exceptions.ConnectionClosed as e:
        print(f"Connection closed with {websocket.remote_address}")

async def main():
    ip_address = socket.gethostbyname(socket.gethostname())
    server = await websockets.serve(send_time_signal, '192.168.220.27', 8765)
    print(f"WebSocket server started on ws://192.168.220.27:8765")
    await server.wait_closed()

asyncio.run(main())
