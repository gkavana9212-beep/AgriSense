"""
AgriSense Smart Irrigation & ESP32 Service
------------------------------------------
Mirrors the exact crop database, growth stages, critical stages, soil advice,
stage messages, thresholds, weather alerts, and ESP32 serial parsing logic
from the existing `irrigation.py` script.

Why a separate module?
`irrigation.py` runs interactive `input()` prompts at module top level, so
importing it directly in Flask would block the web server. Keeping this service
module leaves `irrigation.py` and `esp32_test.py` 100% untouched and working.
"""

import re
import statistics
import time

try:
    import serial
    import serial.tools.list_ports
    SERIAL_AVAILABLE = True
except ImportError:
    serial = None
    SERIAL_AVAILABLE = False


# ==========================================
# 1. CROP & SOIL KNOWLEDGE BASE (from irrigation.py)
# ==========================================

VALID_CROPS = [
    "rice", "maize", "wheat", "ragi", "jowar",
    "bajra", "tur", "bengal gram", "green gram",
    "black gram", "horse gram", "groundnut",
    "soybean", "sunflower", "sesame", "sugarcane",
    "cotton", "tobacco", "tomato", "chilli",
    # Additional AI model crops
    "jute", "coconut", "papaya", "orange", "apple",
    "muskmelon", "watermelon", "grapes", "mango",
    "banana", "pomegranate", "coffee", "mothbeans",
    "mungbean", "blackgram", "pigeonpeas",
    "kidneybeans", "chickpea", "lentil",
]

VALID_SOIL_TYPES = [
    "sandy", "clay", "silty", "loamy", "peaty", "chalky",
]

CROP_STAGES = {
    "groundnut": ["germination", "vegetative", "flowering", "pegging", "pod development", "maturity"],
    "rice": ["nursery", "transplanting", "tillering", "panicle initiation", "flowering", "grain filling", "maturity"],
    "maize": ["germination", "vegetative", "tasseling", "silking", "grain filling", "maturity"],
    "wheat": ["germination", "crown root initiation", "tillering", "stem elongation", "flowering", "grain filling", "maturity"],
    "ragi": ["germination", "vegetative", "tillering", "ear emergence", "grain filling", "maturity"],
    "jowar": ["germination", "vegetative", "booting", "flowering", "grain filling", "maturity"],
    "bajra": ["germination", "vegetative", "booting", "flowering", "grain filling", "maturity"],
    "tur": ["germination", "vegetative", "flowering", "pod development", "maturity"],
    "bengal gram": ["germination", "vegetative", "flowering", "pod development", "seed filling", "maturity"],
    "green gram": ["germination", "vegetative", "flowering", "pod development", "maturity"],
    "black gram": ["germination", "vegetative", "flowering", "pod development", "maturity"],
    "horse gram": ["germination", "vegetative", "flowering", "pod development", "maturity"],
    "soybean": ["germination", "vegetative", "flowering", "pod formation", "seed filling", "maturity"],
    "sunflower": ["germination", "vegetative", "bud formation", "flowering", "seed filling", "maturity"],
    "sesame": ["germination", "vegetative", "flowering", "capsule formation", "seed filling", "maturity"],
    "sugarcane": ["germination", "tillering", "grand growth", "maturity"],
    "cotton": ["germination", "vegetative", "square formation", "flowering", "boll development", "maturity"],
    "tobacco": ["germination", "nursery", "transplanting", "vegetative", "maturity"],
    "tomato": ["nursery", "transplanting", "vegetative", "flowering", "fruit development", "maturity"],
    "chilli": ["nursery", "transplanting", "vegetative", "flowering", "fruit development", "maturity"],
    "jute": ["germination", "vegetative", "branching", "flowering", "maturity"],
    "coconut": ["establishment", "vegetative", "flowering", "nut development", "maturity"],
    "papaya": ["establishment", "vegetative", "flowering", "fruit development", "maturity"],
    "orange": ["vegetative", "flowering", "fruit development", "maturity"],
    "apple": ["dormancy", "bud development", "flowering", "fruit development", "maturity"],
    "muskmelon": ["germination", "vegetative", "flowering", "fruit development", "maturity"],
    "watermelon": ["germination", "vegetative", "flowering", "fruit development", "maturity"],
    "grapes": ["dormancy", "bud development", "flowering", "fruit development", "maturity"],
    "mango": ["vegetative", "flowering", "fruit development", "maturity"],
    "banana": ["establishment", "vegetative", "flowering", "bunch development", "maturity"],
    "pomegranate": ["vegetative", "flowering", "fruit development", "maturity"],
    "coffee": ["establishment", "vegetative", "flowering", "berry development", "maturity"],
    "mothbeans": ["germination", "vegetative", "flowering", "pod development", "maturity"],
    "mungbean": ["germination", "vegetative", "flowering", "pod development", "maturity"],
    "blackgram": ["germination", "vegetative", "flowering", "pod development", "maturity"],
    "pigeonpeas": ["germination", "vegetative", "flowering", "pod development", "maturity"],
    "kidneybeans": ["germination", "vegetative", "flowering", "pod development", "maturity"],
    "chickpea": ["germination", "vegetative", "flowering", "pod development", "maturity"],
    "lentil": ["germination", "vegetative", "flowering", "pod development", "maturity"],
}

CRITICAL_STAGES = {
    "groundnut": ["flowering", "pegging", "pod development"],
    "rice": ["tillering", "panicle initiation", "flowering"],
    "maize": ["tasseling", "silking"],
    "wheat": ["crown root initiation", "tillering"],
    "ragi": ["flowering"],
    "jowar": ["booting", "flowering"],
    "bajra": ["flowering"],
    "tur": ["flowering", "pod development"],
    "bengal gram": ["flowering", "pod development"],
    "green gram": ["flowering", "pod development"],
    "black gram": ["flowering", "pod development"],
    "horse gram": [],
    "soybean": ["flowering", "seed filling"],
    "sunflower": ["flowering", "seed filling"],
    "sesame": ["flowering"],
    "sugarcane": ["grand growth"],
    "cotton": ["flowering", "boll development"],
    "tobacco": [],
    "tomato": ["flowering", "fruit development"],
    "chilli": ["flowering", "fruit development"],
    "jute": ["vegetative", "branching"],
    "coconut": ["flowering", "nut development"],
    "papaya": ["flowering", "fruit development"],
    "orange": ["flowering", "fruit development"],
    "apple": ["flowering", "fruit development"],
    "muskmelon": ["flowering", "fruit development"],
    "watermelon": ["flowering", "fruit development"],
    "grapes": ["flowering", "fruit development"],
    "mango": ["flowering", "fruit development"],
    "banana": ["flowering", "bunch development"],
    "pomegranate": ["flowering", "fruit development"],
    "coffee": ["flowering", "berry development"],
    "mothbeans": ["flowering", "pod development"],
    "mungbean": ["flowering", "pod development"],
    "blackgram": ["flowering", "pod development"],
    "pigeonpeas": ["flowering", "pod development"],
    "kidneybeans": ["flowering", "pod development"],
    "chickpea": ["flowering", "pod development"],
    "lentil": ["flowering", "pod development"],
}

SOIL_ADVICE = {
    "sandy": "Sandy soil drains water quickly. Monitor moisture regularly.",
    "clay": "Clay soil retains water longer. Avoid excess irrigation.",
    "silty": "Silty soil generally retains moisture better than sandy soil.",
    "loamy": "Loamy soil generally provides balanced water retention and drainage.",
    "peaty": "Peaty soil can retain considerable moisture.",
    "chalky": "Chalky soil may drain water quickly. Monitor moisture.",
}

STAGE_MESSAGES = {
    "germination": "Monitor soil moisture during seed establishment.",
    "nursery": "Monitor water during seedling development.",
    "transplanting": "Maintain suitable moisture after transplanting.",
    "vegetative": "Monitor water availability during plant growth.",
    "tillering": "Monitor moisture during tiller development.",
    "crown root initiation": "Pay attention to moisture during root establishment.",
    "stem elongation": "Monitor water during stem growth.",
    "ear emergence": "Monitor crop development and soil moisture.",
    "booting": "Monitor water before flowering.",
    "flowering": "Pay special attention to water availability during flowering.",
    "pegging": "Monitor soil moisture during pegging.",
    "pod development": "Monitor water during pod development.",
    "pod formation": "Monitor moisture during pod formation.",
    "panicle initiation": "Monitor water during panicle development.",
    "tasseling": "Monitor moisture during tasseling.",
    "silking": "Pay attention to water during silking.",
    "grain filling": "Monitor water during grain filling.",
    "seed filling": "Monitor moisture during seed filling.",
    "bud formation": "Monitor moisture during bud development.",
    "capsule formation": "Monitor moisture during capsule development.",
    "grand growth": "Monitor water during rapid crop growth.",
    "square formation": "Monitor moisture during square formation.",
    "boll development": "Monitor moisture during boll development.",
    "fruit development": "Monitor moisture during fruit development.",
    "bunch development": "Monitor moisture during bunch development.",
    "berry development": "Monitor moisture during berry development.",
    "nut development": "Monitor moisture during nut development.",
    "branching": "Monitor moisture during branch development.",
    "establishment": "Monitor moisture during crop establishment.",
    "dormancy": "Monitor crop condition during dormancy.",
    "bud development": "Monitor moisture during bud development.",
    "maturity": "Check crop maturity and avoid unnecessary irrigation.",
}


# ==========================================
# 2. SERIAL PORT HELPERS (REAL ESP32 ONLY)
# ==========================================

def list_serial_ports():
    """Return actually detected serial ports on the computer."""
    if not SERIAL_AVAILABLE:
        return []
    ports = []
    for port in serial.tools.list_ports.comports():
        ports.append({
            "device": port.device,
            "description": port.description,
        })
    return ports


def read_esp32_sensors(port="COM5", baudrate=115200, max_samples=5, timeout_seconds=15):
    """
    Collect real readings from ESP32 (soil moisture + DHT11 temp/humidity)
    using the exact regex patterns from `irrigation.py`.
    NEVER fabricates fallback sensor data if unavailable or timed out.
    """
    if not SERIAL_AVAILABLE:
        return {
            "success": False,
            "error": "pyserial is not installed in this Python environment.",
            "port": port,
        }

    moisture_values = []
    raw_values = []
    temperature_values = []
    humidity_values = []
    sample_lines = []

    esp32 = None
    try:
        esp32 = serial.Serial(port, baudrate, timeout=1)
        time.sleep(2)

        start_time = time.monotonic()
        while (
            len(moisture_values) < max_samples
            or len(temperature_values) < max_samples
            or len(humidity_values) < max_samples
        ):
            if time.monotonic() - start_time > timeout_seconds:
                break

            line = esp32.readline().decode("utf-8", errors="ignore").strip()
            if not line:
                continue

            if len(sample_lines) < 5:
                sample_lines.append(line)

            moisture_match = re.search(r"Preliminary Moisture:\s*([\d.]+)\s*%", line)
            raw_match = re.search(r"(?:Raw Value|Soil Raw):\s*(\d+)", line)
            temperature_match = re.search(r"Temperature:\s*([-+]?\d+(?:\.\d+)?)\s*°?\s*C", line)
            humidity_match = re.search(r"Humidity:\s*([-+]?\d+(?:\.\d+)?)\s*%", line)

            if moisture_match and len(moisture_values) < max_samples:
                value = float(moisture_match.group(1))
                if 0 <= value <= 100:
                    moisture_values.append(value)

            if raw_match and len(raw_values) < max_samples:
                raw_values.append(int(raw_match.group(1)))

            if temperature_match and len(temperature_values) < max_samples:
                value = float(temperature_match.group(1))
                if -10 <= value <= 60:
                    temperature_values.append(value)

            if humidity_match and len(humidity_values) < max_samples:
                value = float(humidity_match.group(1))
                if 0 <= value <= 100:
                    humidity_values.append(value)

    except (serial.SerialException, OSError) as error:
        return {
            "success": False,
            "error": f"Could not connect to ESP32 on {port}: {error}",
            "port": port,
        }
    finally:
        if esp32 is not None and esp32.is_open:
            esp32.close()

    if not moisture_values and not temperature_values and not humidity_values:
        return {
            "success": False,
            "error": (
                f"Connected to {port}, but no matching ESP32/DHT11 lines were received within "
                f"{timeout_seconds}s. Verify your ESP32 sketch output format and baud rate ({baudrate})."
            ),
            "port": port,
            "sample_lines": sample_lines,
        }

    return {
        "success": True,
        "port": port,
        "moisture": round(float(statistics.median(moisture_values)), 1) if moisture_values else None,
        "raw_value": int(statistics.median(raw_values)) if raw_values else None,
        "temperature": round(float(statistics.median(temperature_values)), 1) if temperature_values else None,
        "humidity": round(float(statistics.median(humidity_values)), 1) if humidity_values else None,
        "moisture_samples": len(moisture_values),
        "temp_samples": len(temperature_values),
        "humidity_samples": len(humidity_values),
        "source": "ESP32 (live serial median)",
        "calibration_note": (
            "Soil moisture values are preliminary readings. Sensor calibration is required "
            "before field deployment."
        ),
    }


# ==========================================
# 3. IRRIGATION ADVISORY ENGINE (from irrigation.py)
# ==========================================

def analyze_irrigation(
    crop,
    soil_type,
    growth_stage,
    moisture,
    rainfall,
    temperature=None,
    humidity=None,
    moisture_source="Manual input",
    temperature_source="Manual input",
    humidity_source="Manual input",
    raw_sensor_value=None,
):
    """Run the exact advisory rules from `irrigation.py` and return structured JSON."""
    crop = str(crop).strip().lower()
    soil_type = str(soil_type).strip().lower()
    growth_stage = str(growth_stage).strip().lower()

    if crop not in VALID_CROPS:
        return None, f"Unsupported crop '{crop}'."
    if soil_type not in VALID_SOIL_TYPES:
        return None, f"Unsupported soil type '{soil_type}'."

    available_stages = CROP_STAGES.get(crop, [])
    if growth_stage not in available_stages:
        return None, f"Invalid growth stage '{growth_stage}' for {crop}."

    # Soil analysis
    soil_note = SOIL_ADVICE[soil_type]

    # Growth stage analysis
    stage_note = STAGE_MESSAGES.get(growth_stage, "Monitor crop growth and soil moisture.")

    # Critical stage check
    is_critical = growth_stage in CRITICAL_STAGES.get(crop, [])
    priority_label = (
        "Critical water-sensitive growth stage"
        if is_critical
        else "Standard monitoring stage"
    )
    priority_message = (
        "Important: Critical water-sensitive growth stage. Give special attention to soil moisture."
        if is_critical
        else "Continue monitoring moisture during this stage."
    )

    # Irrigation recommendation rules (identical thresholds to irrigation.py)
    if moisture <= 30:
        condition_label = "Low moisture"
        severity = "high"
        if rainfall >= 10:
            recommendation_summary = "Recent rainfall recorded. Recheck soil moisture before irrigation."
            recommendation_steps = [
                "Recent rainfall (>= 10 mm) was entered.",
                "Recheck soil moisture before starting irrigation.",
            ]
        else:
            recommendation_summary = "Irrigation may be required. Check crop-specific water requirements."
            recommendation_steps = [
                "Soil moisture is at or below the preliminary 30% threshold.",
                "Irrigation may be required — manually verify field condition.",
                "Check crop-specific water requirements before watering.",
            ]
    elif moisture <= 60:
        condition_label = "Moderate moisture"
        severity = "medium"
        recommendation_summary = "Continue monitoring soil moisture."
        recommendation_steps = [
            "Moisture is within the preliminary moderate band (31%–60%).",
            "Continue monitoring soil moisture and upcoming weather.",
        ]
    else:
        condition_label = "High moisture"
        severity = "low"
        recommendation_summary = "No immediate irrigation indicated. Continue monitoring soil conditions."
        recommendation_steps = [
            "Moisture exceeds the preliminary 60% threshold.",
            "No immediate irrigation is indicated.",
            "Continue monitoring soil conditions and drainage.",
        ]

    # Weather alerts (exact rules from irrigation.py)
    alerts = []
    if temperature is not None and temperature >= 35:
        alerts.append({
            "level": "warning",
            "title": "High Temperature Alert",
            "message": f"Temperature is {temperature}°C (>= 35°C). Monitor crop heat stress and moisture loss.",
        })
    if humidity is not None and humidity < 30:
        alerts.append({
            "level": "warning",
            "title": "Low Atmospheric Humidity",
            "message": f"Humidity is {humidity}% (< 30%). Increased evaporation may lower soil moisture faster.",
        })
    if rainfall >= 10:
        alerts.append({
            "level": "info",
            "title": "Significant Recent Rainfall",
            "message": f"{rainfall} mm of recent rainfall recorded. Recheck soil moisture before watering.",
        })

    return {
        "crop": crop,
        "soil_type": soil_type,
        "growth_stage": growth_stage,
        "moisture": round(float(moisture), 1),
        "moisture_source": moisture_source,
        "temperature": round(float(temperature), 1) if temperature is not None else None,
        "temperature_source": temperature_source if temperature is not None else "Not provided",
        "humidity": round(float(humidity), 1) if humidity is not None else None,
        "humidity_source": humidity_source if humidity is not None else "Not provided",
        "rainfall": round(float(rainfall), 1),
        "raw_sensor_value": raw_sensor_value,
        "condition_label": condition_label,
        "severity": severity,
        "recommendation_summary": recommendation_summary,
        "recommendation_steps": recommendation_steps,
        "soil_advice": soil_note,
        "stage_advice": stage_note,
        "is_critical_stage": is_critical,
        "priority_label": priority_label,
        "priority_message": priority_message,
        "alerts": alerts,
        "notes": [
            "Soil moisture thresholds (<=30%, 31–60%, >60%) are preliminary demonstration values from irrigation.py.",
            "Sensor calibration is required before real field deployment.",
            "NPK values are NOT read by a physical sensor — laboratory soil reports must be used.",
            "Automatic relay and pump control are NOT implemented in this project yet (advisory only).",
            "Crop stages and irrigation alerts are demonstration guidance, not a substitute for agronomic advice.",
        ],
    }, None


def get_irrigation_metadata():
    """Return lists and mappings needed to populate UI dropdowns."""
    return {
        "crops": VALID_CROPS,
        "soil_types": VALID_SOIL_TYPES,
        "crop_stages": CROP_STAGES,
        "critical_stages": CRITICAL_STAGES,
        "serial_available": SERIAL_AVAILABLE,
        "serial_ports": list_serial_ports(),
    }
