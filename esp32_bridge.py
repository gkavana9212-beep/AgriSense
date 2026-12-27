
import json
import os
import re
import time
import urllib.request
import urllib.error

import serial

# AgriSense cloud settings
SERVER_URL = "https://agrisense-e98p.onrender.com/api/sensors/ingest"
SERIAL_PORT = "COM5"
BAUD_RATE = 115200

TOKEN = os.environ.get("ESP32_INGEST_TOKEN")

if not TOKEN:
    raise SystemExit(
        "ESP32_INGEST_TOKEN is missing. Set it in PowerShell before starting."
    )

TOKEN = TOKEN.strip()

# Latest genuine ESP32 readings
readings = {
    "moisture": None,
    "temperature": None,
    "humidity": None,
    "raw_value": None
}

last_sent = 0
SEND_INTERVAL = 5


def post_readings():
    payload = {
        "moisture": readings["moisture"],
        "temperature": readings["temperature"],
        "humidity": readings["humidity"],
        "raw_value": readings["raw_value"]
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        SERVER_URL,
        data=data,
        headers={
            "Content-Type": "application/json",
            "X-ESP32-TOKEN": TOKEN
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            print("Cloud upload successful:", response.status)
            print("Readings:", payload)

    except urllib.error.HTTPError as error:
        print("Cloud upload failed:", error.code)
        print(error.read().decode("utf-8", errors="replace"))

    except Exception as error:
        print("Cloud connection error:", error)


def main():
    global last_sent

    print("AgriSense ESP32 Bridge")
    print("Connecting to", SERIAL_PORT, "...")

    try:
        board = serial.Serial(
            SERIAL_PORT,
            BAUD_RATE,
            timeout=1
        )
    except serial.SerialException as error:
        print("Could not open ESP32 serial port:", error)
        print("Check USB cable, COM port and Serial Monitor.")
        return

    print("ESP32 connected. Waiting for real sensor readings...")
    time.sleep(2)

    try:
        while True:
            line = board.readline().decode(
                "utf-8", errors="ignore"
            ).strip()

            if not line:
                continue

            print("ESP32:", line)

            moisture_match = re.search(
                r"Preliminary Moisture:\s*(-?\d+(?:\.\d+)?)\s*%",
                line,
                re.IGNORECASE
            )

            # Accept both old and current ESP32 output labels
            raw_match = re.search(
                r"(?:Soil Raw|Raw Moisture|Raw Value):\s*(\d+)",
                line,
                re.IGNORECASE
            )

            temperature_match = re.search(
                r"Temperature:\s*(-?\d+(?:\.\d+)?)",
                line,
                re.IGNORECASE
            )

            humidity_match = re.search(
                r"Humidity:\s*(-?\d+(?:\.\d+)?)\s*%",
                line,
                re.IGNORECASE
            )

            if moisture_match:
                readings["moisture"] = float(moisture_match.group(1))

            if raw_match:
                readings["raw_value"] = int(raw_match.group(1))

            if temperature_match:
                readings["temperature"] = float(
                    temperature_match.group(1)
                )

            if humidity_match:
                readings["humidity"] = float(humidity_match.group(1))

            complete = all(
                readings[key] is not None
                for key in ("moisture", "temperature", "humidity", "raw_value")
            )

            now = time.monotonic()

            if complete and now - last_sent >= SEND_INTERVAL:
                post_readings()
                last_sent = now

    except KeyboardInterrupt:
        print("\nBridge stopped by user.")

    finally:
        board.close()
        print("Serial port closed.")


if __name__ == "__main__":
    main()
