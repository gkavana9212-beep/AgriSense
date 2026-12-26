
import serial
import time
import re

esp = serial.Serial('COM5', 115200, timeout=2)

time.sleep(2)

print("===== AGRISENSE LIVE SENSOR DATA =====")

try:
    while True:
        line = esp.readline().decode('utf-8', errors='ignore').strip()

        soil_match = re.search(r'Preliminary Moisture:\s*(\d+)%', line)
        temp_match = re.search(r'Temperature:\s*([\d.]+)\s*°C', line)
        humidity_match = re.search(r'Humidity:\s*([\d.]+)%', line)

        if soil_match and temp_match and humidity_match:
            moisture = int(soil_match.group(1))
            temperature = float(temp_match.group(1))
            humidity = float(humidity_match.group(1))

            print("--------------------------------")
            print("Soil Moisture:", moisture, "%")
            print("Temperature:", temperature, "°C")
            print("Humidity:", humidity, "%")

except KeyboardInterrupt:
    print("\nProgram stopped.")

finally:
    esp.close()
