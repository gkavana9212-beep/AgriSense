
import serial
import time
import re
import statistics

from predict_crop import predict_crop


print("\n========== AGRISENSE SMART AGRICULTURE SYSTEM ==========")


# ==========================================
# 1. CROP DATABASE
# ==========================================

valid_crops = [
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
    "kidneybeans", "chickpea", "lentil"
]

valid_soil_types = [
    "sandy", "clay", "silty", "loamy", "peaty", "chalky"
]


# Growth stages

crop_stages = {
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

    # Additional AI model crops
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
    "lentil": ["germination", "vegetative", "flowering", "pod development", "maturity"]
}


critical_stages = {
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
    "lentil": ["flowering", "pod development"]
}


# ==========================================
# 2. INPUT VALIDATION
# ==========================================

def get_number(message, minimum=None, maximum=None):
    while True:
        try:
            value = float(input(message))

            if minimum is not None and value < minimum:
                print("Value is too low.")
                continue

            if maximum is not None and value > maximum:
                print("Value is too high.")
                continue

            return value

        except ValueError:
            print("Please enter a valid number.")


# ==========================================
# 3. SOIL INFORMATION
# ==========================================

print("\n========== SOIL INFORMATION ==========")

print("Enter actual soil laboratory readings where available.")
print("Do not enter estimated NPK values as measured values.")

N = get_number("Enter Nitrogen (N): ", 0)
P = get_number("Enter Phosphorus (P): ", 0)
K = get_number("Enter Potassium (K): ", 0)
ph = get_number("Enter soil pH: ", 0, 14)

soil_type = input("Enter soil type: ").strip().lower()

while soil_type not in valid_soil_types:
    print("Invalid soil type.")
    soil_type = input("Enter soil type: ").strip().lower()


# ==========================================
# 4. ESP32 SENSOR CONNECTION
# ==========================================

print("\n========== ESP32 SENSOR CONNECTION ==========")

moisture_values = []
raw_values = []
temperature_values = []
humidity_values = []

esp32 = None

try:
    print("Connecting to ESP32 on COM5...")

    esp32 = serial.Serial("COM5", 115200, timeout=1)

    time.sleep(2)

    print("ESP32 connected successfully!")
    print("Collecting sensor readings...")

    start_time = time.monotonic()

    while (
        len(moisture_values) < 10
        or len(temperature_values) < 10
        or len(humidity_values) < 10
    ):

        if time.monotonic() - start_time > 30:
            print("Sensor reading timeout.")
            break

        line = esp32.readline().decode(
            "utf-8", errors="ignore"
        ).strip()

        moisture_match = re.search(
            r"Preliminary Moisture:\s*([\d.]+)\s*%", line
        )

        raw_match = re.search(
            r"(?:Raw Value|Soil Raw):\s*(\d+)", line
        )

        temperature_match = re.search(
            r"Temperature:\s*([-+]?\d+(?:\.\d+)?)\s*°?\s*C",
            line
        )

        humidity_match = re.search(
            r"Humidity:\s*([-+]?\d+(?:\.\d+)?)\s*%", line
        )

        if moisture_match and len(moisture_values) < 10:
            value = float(moisture_match.group(1))
            if 0 <= value <= 100:
                moisture_values.append(value)

        if raw_match and len(raw_values) < 10:
            raw_values.append(int(raw_match.group(1)))

        if temperature_match and len(temperature_values) < 10:
            value = float(temperature_match.group(1))
            if -10 <= value <= 60:
                temperature_values.append(value)

        if humidity_match and len(humidity_values) < 10:
            value = float(humidity_match.group(1))
            if 0 <= value <= 100:
                humidity_values.append(value)

except (serial.SerialException, OSError) as error:
    print("ESP32 connection failed:", error)

finally:
    if esp32 is not None and esp32.is_open:
        esp32.close()


# ==========================================
# 5. SENSOR RESULTS
# ==========================================

print("\n========== SENSOR RESULTS ==========")

if len(moisture_values) >= 5:
    moisture = statistics.median(moisture_values)
    print("Soil moisture:", moisture, "% (ESP32)")
else:
    print("Insufficient soil sensor readings.")
    moisture = get_number("Enter soil moisture manually (%): ", 0, 100)
    print("Soil moisture source: Manual input")

if len(temperature_values) >= 5:
    temperature = statistics.median(temperature_values)
    print("Temperature:", temperature, "°C (DHT11)")
else:
    print("Insufficient temperature readings.")
    temperature = get_number("Enter temperature manually (°C): ", -10, 60)
    print("Temperature source: Manual input")

if len(humidity_values) >= 5:
    humidity = statistics.median(humidity_values)
    print("Humidity:", humidity, "% (DHT11)")
else:
    print("Insufficient humidity readings.")
    humidity = get_number("Enter humidity manually (%): ", 0, 100)
    print("Humidity source: Manual input")

raw_sensor_value = (
    int(statistics.median(raw_values))
    if raw_values else None
)

print("Raw soil sensor value:", raw_sensor_value)


# ==========================================
# 6. RAINFALL INFORMATION
# ==========================================

print("\n========== RAINFALL INFORMATION ==========")

rainfall = get_number("Enter recent rainfall in mm: ", 0)


# ==========================================
# 7. AI CROP RECOMMENDATION
# ==========================================

print("\n========== AI CROP RECOMMENDATION ==========")

try:
    recommended_crop = predict_crop(
        N, P, K,
        temperature,
        humidity,
        ph,
        rainfall
    )

    recommended_crop = str(recommended_crop).strip().lower()

    print("AI recommended crop:", recommended_crop)

except Exception as error:
    print("AI prediction could not be completed:", error)
    recommended_crop = None


# ==========================================
# 8. CROP SELECTION
# ==========================================

print("\n========== CROP SELECTION ==========")

if recommended_crop is not None and recommended_crop in valid_crops:

    print("1. Use AI recommended crop:", recommended_crop)
    print("2. Enter crop manually")

    while True:
        choice = input("Select option (1 or 2): ").strip()

        if choice == "1":
            crop = recommended_crop
            break

        elif choice == "2":
            crop = input("Enter crop name: ").strip().lower()

            if crop in valid_crops:
                break

            print("Crop not supported.")

        else:
            print("Please enter 1 or 2.")

else:
    print("AI result unavailable or unsupported.")
    crop = input("Enter crop name manually: ").strip().lower()

    while crop not in valid_crops:
        print("Crop not supported.")
        crop = input("Enter crop name manually: ").strip().lower()

print("Selected crop:", crop)
print("Soil type:", soil_type)


# ==========================================
# 9. GROWTH STAGE SELECTION
# ==========================================

print("\n========== CROP GROWTH STAGES ==========")

available_stages = crop_stages[crop]

for i, growth_stage in enumerate(available_stages, start=1):
    print(i, ".", growth_stage)

while True:
    try:
        choice = int(input("Select growth stage number: "))

        if 1 <= choice <= len(available_stages):
            stage = available_stages[choice - 1]
            break

        print("Invalid stage number.")

    except ValueError:
        print("Enter a valid number.")

print("Selected stage:", stage)


# ==========================================
# 10. IRRIGATION REPORT
# ==========================================

print("\n========== AGRISENSE IRRIGATION REPORT ==========")

print("AI recommended crop:", recommended_crop)
print("Selected crop:", crop)
print("Soil type:", soil_type)
print("Growth stage:", stage)
print("Nitrogen:", N)
print("Phosphorus:", P)
print("Potassium:", K)
print("Soil pH:", ph)
print("Soil moisture:", moisture, "%")
print("Temperature:", temperature, "°C")
print("Humidity:", humidity, "%")
print("Rainfall:", rainfall, "mm")
print("Raw sensor reading:", raw_sensor_value)


# ==========================================
# 11. SOIL ANALYSIS
# ==========================================

soil_advice = {
    "sandy": "Sandy soil drains water quickly. Monitor moisture regularly.",
    "clay": "Clay soil retains water longer. Avoid excess irrigation.",
    "silty": "Silty soil generally retains moisture better than sandy soil.",
    "loamy": "Loamy soil generally provides balanced water retention and drainage.",
    "peaty": "Peaty soil can retain considerable moisture.",
    "chalky": "Chalky soil may drain water quickly. Monitor moisture."
}

print("\n========== SOIL ANALYSIS ==========")
print(soil_advice[soil_type])


# ==========================================
# 12. GROWTH STAGE ANALYSIS
# ==========================================

stage_messages = {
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
    "capsule formation": "Monitor water during capsule development.",
    "grand growth": "Monitor water during rapid crop growth.",
    "square formation": "Monitor moisture during square formation.",
    "boll development": "Monitor water during boll development.",
    "fruit development": "Monitor moisture during fruit development.",
    "bunch development": "Monitor moisture during bunch development.",
    "berry development": "Monitor moisture during berry development.",
    "nut development": "Monitor moisture during nut development.",
    "branching": "Monitor moisture during branch development.",
    "establishment": "Monitor moisture during crop establishment.",
    "dormancy": "Monitor crop condition during dormancy.",
    "bud development": "Monitor moisture during bud development.",
    "maturity": "Check crop maturity and avoid unnecessary irrigation."
}

print("\n========== GROWTH STAGE ANALYSIS ==========")
print(stage_messages.get(stage, "Monitor crop growth and soil moisture."))


# ==========================================
# 13. CRITICAL STAGE ANALYSIS
# ==========================================

print("\n========== CROP IRRIGATION PRIORITY ==========")

if stage in critical_stages.get(crop, []):
    print("Important: Critical water-sensitive growth stage.")
    print("Give special attention to soil moisture.")
else:
    print("Continue monitoring moisture during this stage.")


# ==========================================
# 14. IRRIGATION RECOMMENDATION
# ==========================================

print("\n========== IRRIGATION RECOMMENDATION ==========")

if moisture <= 30:

    print("Soil condition: Low moisture")

    if rainfall >= 10:
        print("Recent rainfall recorded.")
        print("Recheck soil moisture before irrigation.")
    else:
        print("Irrigation may be required.")
        print("Check crop-specific water requirements.")

elif moisture <= 60:

    print("Soil condition: Moderate moisture")
    print("Continue monitoring soil moisture.")

else:

    print("Soil condition: High moisture")
    print("No immediate irrigation indicated.")
    print("Continue monitoring soil conditions.")


# ==========================================
# 15. WEATHER ALERTS
# ==========================================

print("\n========== WEATHER ALERTS ==========")

if temperature >= 35:
    print("Alert: High temperature.")

if humidity < 30:
    print("Alert: Low atmospheric humidity.")

if rainfall >= 10:
    print("Information: Significant recent rainfall recorded.")


# ==========================================
# 16. IMPORTANT NOTES
# ==========================================

print("\n========== IMPORTANT NOTES ==========")

print("1. Crop recommendation is generated using the trained AI model.")
print("2. Irrigation analysis uses crop, soil, growth stage and sensor readings.")
print("3. NPK values must come from actual soil information.")
print("4. No physical NPK sensor is used in this project.")
print("5. Soil moisture thresholds are preliminary demonstration values.")
print("6. Sensor calibration is required before field deployment.")
print("7. Median readings help reduce sensor fluctuations.")
print("8. Manual fallback is used when sensor readings are insufficient.")
print("9. Temperature and humidity are collected using DHT11.")
print("10. Relay and pump automation are not included in this test.")
print("11. Crop stages and irrigation alerts are demonstration guidance,")
print("    not a substitute for crop-specific agricultural advice.")

print("\n========== AGRISENSE SYSTEM COMPLETED ==========")
