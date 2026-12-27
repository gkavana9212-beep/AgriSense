
"""AgriSense irrigation report translations."""

TRANSLATIONS = {
    "en": {
        "low": "Low moisture",
        "moderate": "Moderate moisture",
        "high": "High moisture",
        "critical": "Critical water-sensitive growth stage",
        "standard": "Standard monitoring stage",
        "soil": {
            "sandy": "Sandy soil drains water quickly. Monitor moisture regularly.",
            "clay": "Clay soil retains water longer. Avoid excess irrigation.",
            "silty": "Silty soil generally retains moisture better than sandy soil.",
            "loamy": "Loamy soil generally provides balanced water retention and drainage.",
            "peaty": "Peaty soil can retain considerable moisture.",
            "chalky": "Chalky soil may drain water quickly. Monitor moisture.",
        },
        "stage": {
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
        },
        "priority_message": {
            True: "Important: Critical water-sensitive growth stage. Give special attention to soil moisture.",
            False: "Continue monitoring moisture during this stage.",
        },
        "summary": {
            "rain_low": "Recent rainfall recorded. Recheck soil moisture before irrigation.",
            "low": "Irrigation may be required. Check crop-specific water requirements.",
            "moderate": "Continue monitoring soil moisture.",
            "high": "No immediate irrigation indicated. Continue monitoring soil conditions.",
        },
        "steps": {
            "rain": "Recent rainfall (>= 10 mm) was entered.",
            "recheck": "Recheck soil moisture before starting irrigation.",
            "low": "Soil moisture is at or below the preliminary 30% threshold.",
            "verify": "Irrigation may be required — manually verify field condition.",
            "requirements": "Check crop-specific water requirements before watering.",
            "moderate": "Moisture is within the preliminary moderate band (31%–60%).",
            "monitor": "Continue monitoring soil moisture and upcoming weather.",
            "high": "Moisture exceeds the preliminary 60% threshold.",
            "none": "No immediate irrigation is indicated.",
            "drainage": "Continue monitoring soil conditions and drainage.",
        },
        "alerts": {
            "temperature_title": "High Temperature Alert",
            "temperature_message": "Temperature is {value}°C (>= 35°C). Monitor crop heat stress and moisture loss.",
            "humidity_title": "Low Atmospheric Humidity",
            "humidity_message": "Humidity is {value}% (< 30%). Increased evaporation may lower soil moisture faster.",
            "rain_title": "Significant Recent Rainfall",
            "rain_message": "{value} mm of recent rainfall recorded. Recheck soil moisture before watering.",
        },
        "notes": [
            "Soil moisture thresholds (<=30%, 31–60%, >60%) are preliminary demonstration values from irrigation.py.",
            "Sensor calibration is required before real field deployment.",
            "NPK values are NOT read by a physical sensor — laboratory soil reports must be used.",
            "Automatic relay and pump control are NOT implemented in this project yet (advisory only).",
            "Crop stages and irrigation alerts are demonstration guidance, not a substitute for agronomic advice.",
        ],
    },

    "kn": {
        "low": "ಮಣ್ಣಿನ ತೇವಾಂಶ ಕಡಿಮೆ",
        "moderate": "ಮಧ್ಯಮ ಮಣ್ಣಿನ ತೇವಾಂಶ",
        "high": "ಮಣ್ಣಿನ ತೇವಾಂಶ ಹೆಚ್ಚು",
        "critical": "ನೀರಿನ ಅಗತ್ಯ ಹೆಚ್ಚಿರುವ ನಿರ್ಣಾಯಕ ಬೆಳವಣಿಗೆಯ ಹಂತ",
        "standard": "ಸಾಮಾನ್ಯ ಮೇಲ್ವಿಚಾರಣೆಯ ಹಂತ",
        "soil": {
            "sandy": "ಮರಳು ಮಣ್ಣು ನೀರನ್ನು ಬೇಗನೆ ಹರಿಸುತ್ತದೆ. ತೇವಾಂಶವನ್ನು ನಿಯಮಿತವಾಗಿ ಪರಿಶೀಲಿಸಿ.",
            "clay": "ಜೇಡಿ ಮಣ್ಣು ನೀರನ್ನು ಹೆಚ್ಚು ಕಾಲ ಹಿಡಿದಿಡುತ್ತದೆ. ಅತಿಯಾದ ನೀರಾವರಿಯನ್ನು ತಪ್ಪಿಸಿ.",
            "silty": "ಸಿಲ್ಟ್ ಮಣ್ಣು ಸಾಮಾನ್ಯವಾಗಿ ಮರಳು ಮಣ್ಣಿಗಿಂತ ಹೆಚ್ಚು ತೇವಾಂಶವನ್ನು ಉಳಿಸಿಕೊಳ್ಳುತ್ತದೆ.",
            "loamy": "ಲೋಮಿ ಮಣ್ಣು ನೀರಿನ ಹಿಡಿತ ಮತ್ತು ಹರಿವಿನ ನಡುವೆ ಉತ್ತಮ ಸಮತೋಲನ ನೀಡುತ್ತದೆ.",
            "peaty": "ಪೀಟ್ ಮಣ್ಣು ಹೆಚ್ಚಿನ ತೇವಾಂಶವನ್ನು ಉಳಿಸಿಕೊಳ್ಳಬಹುದು.",
            "chalky": "ಸುಣ್ಣದ ಮಣ್ಣು ನೀರನ್ನು ಬೇಗನೆ ಹರಿಸಬಹುದು. ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
        },
        "stage": {
            "germination": "ಬೀಜ ಮೊಳಕೆಯೊಡೆಯುವ ಸಮಯದಲ್ಲಿ ಮಣ್ಣಿನ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "nursery": "ಸಸಿಗಳ ಬೆಳವಣಿಗೆಯ ಸಮಯದಲ್ಲಿ ನೀರಿನ ಪ್ರಮಾಣವನ್ನು ಗಮನಿಸಿ.",
            "transplanting": "ನಾಟಿ ಮಾಡಿದ ನಂತರ ಸೂಕ್ತ ತೇವಾಂಶವನ್ನು ಕಾಪಾಡಿಕೊಳ್ಳಿ.",
            "vegetative": "ಸಸ್ಯದ ಬೆಳವಣಿಗೆಯ ಸಮಯದಲ್ಲಿ ನೀರಿನ ಲಭ್ಯತೆಯನ್ನು ಗಮನಿಸಿ.",
            "tillering": "ಕವಲುಗಳು ಬೆಳೆಯುವ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "crown root initiation": "ಬೇರುಗಳ ಬೆಳವಣಿಗೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶದ ಬಗ್ಗೆ ಗಮನ ಕೊಡಿ.",
            "stem elongation": "ಕಾಂಡ ಬೆಳೆಯುವ ಸಮಯದಲ್ಲಿ ನೀರಿನ ಲಭ್ಯತೆಯನ್ನು ಗಮನಿಸಿ.",
            "ear emergence": "ಬೆಳೆಯ ಬೆಳವಣಿಗೆ ಮತ್ತು ಮಣ್ಣಿನ ತೇವಾಂಶವನ್ನು ಗಮನಿಸಿ.",
            "booting": "ಹೂ ಬಿಡುವ ಮೊದಲು ನೀರಿನ ಪ್ರಮಾಣವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "flowering": "ಹೂ ಬಿಡುವ ಸಮಯದಲ್ಲಿ ನೀರಿನ ಲಭ್ಯತೆಗೆ ವಿಶೇಷ ಗಮನ ಕೊಡಿ.",
            "pegging": "ಪೆಗ್ಗಿಂಗ್ ಹಂತದಲ್ಲಿ ಮಣ್ಣಿನ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "pod development": "ಕಾಯಿ ಬೆಳವಣಿಗೆಯ ಸಮಯದಲ್ಲಿ ನೀರಿನ ಪ್ರಮಾಣವನ್ನು ಗಮನಿಸಿ.",
            "pod formation": "ಕಾಯಿ ರಚನೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "panicle initiation": "ತೆನೆ ರೂಪುಗೊಳ್ಳುವ ಸಮಯದಲ್ಲಿ ನೀರಿನ ಪ್ರಮಾಣವನ್ನು ಗಮನಿಸಿ.",
            "tasseling": "ಟ್ಯಾಸೆಲಿಂಗ್ ಹಂತದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "silking": "ಸಿಲ್ಕಿಂಗ್ ಹಂತದಲ್ಲಿ ನೀರಿನ ಲಭ್ಯತೆಗೆ ಗಮನ ಕೊಡಿ.",
            "grain filling": "ಧಾನ್ಯ ತುಂಬುವ ಸಮಯದಲ್ಲಿ ನೀರಿನ ಪ್ರಮಾಣವನ್ನು ಗಮನಿಸಿ.",
            "seed filling": "ಬೀಜ ತುಂಬುವ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "bud formation": "ಮೊಗ್ಗು ರೂಪುಗೊಳ್ಳುವ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಗಮನಿಸಿ.",
            "capsule formation": "ಕ್ಯಾಪ್ಸ್ಯೂಲ್ ರಚನೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "grand growth": "ಬೆಳೆ ವೇಗವಾಗಿ ಬೆಳೆಯುವ ಸಮಯದಲ್ಲಿ ನೀರಿನ ಪ್ರಮಾಣವನ್ನು ಗಮನಿಸಿ.",
            "square formation": "ಸ್ಕ್ವೇರ್ ರಚನೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "boll development": "ಹತ್ತಿ ಕಾಯಿಯ ಬೆಳವಣಿಗೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಗಮನಿಸಿ.",
            "fruit development": "ಹಣ್ಣಿನ ಬೆಳವಣಿಗೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "bunch development": "ಗೊಂಚಲು ಬೆಳವಣಿಗೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಗಮನಿಸಿ.",
            "berry development": "ಬೆರ್ರಿ ಬೆಳವಣಿಗೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "nut development": "ಕಾಯಿ ಬೆಳವಣಿಗೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಗಮನಿಸಿ.",
            "branching": "ರೆಂಬೆಗಳ ಬೆಳವಣಿಗೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "establishment": "ಬೆಳೆ ಸ್ಥಾಪನೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಗಮನಿಸಿ.",
            "dormancy": "ಸುಪ್ತಾವಸ್ಥೆಯಲ್ಲಿ ಬೆಳೆಯ ಸ್ಥಿತಿಯನ್ನು ಗಮನಿಸಿ.",
            "bud development": "ಮೊಗ್ಗಿನ ಬೆಳವಣಿಗೆಯ ಸಮಯದಲ್ಲಿ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "maturity": "ಬೆಳೆಯ ಪಕ್ವತೆಯನ್ನು ಪರಿಶೀಲಿಸಿ ಮತ್ತು ಅನಗತ್ಯ ನೀರಾವರಿಯನ್ನು ತಪ್ಪಿಸಿ.",
        },
        "priority_message": {
            True: "ಮುಖ್ಯ: ಇದು ನೀರಿನ ಅಗತ್ಯ ಹೆಚ್ಚಿರುವ ನಿರ್ಣಾಯಕ ಬೆಳವಣಿಗೆಯ ಹಂತ. ಮಣ್ಣಿನ ತೇವಾಂಶಕ್ಕೆ ವಿಶೇಷ ಗಮನ ಕೊಡಿ.",
            False: "ಈ ಹಂತದಲ್ಲಿ ಮಣ್ಣಿನ ತೇವಾಂಶವನ್ನು ನಿರಂತರವಾಗಿ ಪರಿಶೀಲಿಸಿ.",
        },
        "summary": {
            "rain_low": "ಇತ್ತೀಚಿನ ಮಳೆಯಾಗಿದೆ. ನೀರಾವರಿ ಮಾಡುವ ಮೊದಲು ಮಣ್ಣಿನ ತೇವಾಂಶವನ್ನು ಮತ್ತೊಮ್ಮೆ ಪರಿಶೀಲಿಸಿ.",
            "low": "ನೀರಾವರಿ ಅಗತ್ಯವಿರಬಹುದು. ಬೆಳೆಗೆ ಬೇಕಾದ ನೀರಿನ ಪ್ರಮಾಣವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "moderate": "ಮಣ್ಣಿನ ತೇವಾಂಶವನ್ನು ನಿರಂತರವಾಗಿ ಗಮನಿಸಿ.",
            "high": "ತಕ್ಷಣ ನೀರಾವರಿ ಅಗತ್ಯವಿಲ್ಲ. ಮಣ್ಣಿನ ಸ್ಥಿತಿಯನ್ನು ಗಮನಿಸುತ್ತಿರಿ.",
        },
        "steps": {
            "rain": "ಇತ್ತೀಚಿನ ಮಳೆಯ ಪ್ರಮಾಣ 10 ಮಿ.ಮೀ. ಅಥವಾ ಹೆಚ್ಚು ಎಂದು ನಮೂದಿಸಲಾಗಿದೆ.",
            "recheck": "ನೀರಾವರಿ ಪ್ರಾರಂಭಿಸುವ ಮೊದಲು ಮಣ್ಣಿನ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "low": "ಮಣ್ಣಿನ ತೇವಾಂಶ ಪ್ರಾಥಮಿಕ 30% ಮಿತಿಗಿಂತ ಕಡಿಮೆ ಅಥವಾ ಸಮವಾಗಿದೆ.",
            "verify": "ನೀರಾವರಿ ಅಗತ್ಯವಿರಬಹುದು — ಹೊಲದ ಸ್ಥಿತಿಯನ್ನು ಕೈಯಾರೆ ಪರಿಶೀಲಿಸಿ.",
            "requirements": "ನೀರು ಹಾಕುವ ಮೊದಲು ಬೆಳೆಗೆ ಬೇಕಾದ ನೀರಿನ ಪ್ರಮಾಣವನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "moderate": "ತೇವಾಂಶವು ಪ್ರಾಥಮಿಕ ಮಧ್ಯಮ ಮಟ್ಟದಲ್ಲಿದೆ (31%–60%).",
            "monitor": "ಮಣ್ಣಿನ ತೇವಾಂಶ ಮತ್ತು ಮುಂಬರುವ ಹವಾಮಾನವನ್ನು ಗಮನಿಸಿ.",
            "high": "ಮಣ್ಣಿನ ತೇವಾಂಶ ಪ್ರಾಥಮಿಕ 60% ಮಿತಿಗಿಂತ ಹೆಚ್ಚಾಗಿದೆ.",
            "none": "ತಕ್ಷಣ ನೀರಾವರಿ ಅಗತ್ಯವಿಲ್ಲ.",
            "drainage": "ಮಣ್ಣಿನ ಸ್ಥಿತಿ ಮತ್ತು ನೀರಿನ ಹರಿವನ್ನು ಗಮನಿಸುತ್ತಿರಿ.",
        },
        "alerts": {
            "temperature_title": "ಹೆಚ್ಚಿನ ತಾಪಮಾನದ ಎಚ್ಚರಿಕೆ",
            "temperature_message": "ತಾಪಮಾನ {value}°C ಇದೆ (>= 35°C). ಬೆಳೆ ಮೇಲಿನ ಬಿಸಿಲಿನ ಒತ್ತಡ ಮತ್ತು ತೇವಾಂಶ ನಷ್ಟವನ್ನು ಗಮನಿಸಿ.",
            "humidity_title": "ಕಡಿಮೆ ವಾತಾವರಣದ ಆರ್ದ್ರತೆ",
            "humidity_message": "ಆರ್ದ್ರತೆ {value}% ಇದೆ (< 30%). ಆವಿಯಾಗುವಿಕೆ ಹೆಚ್ಚಾಗಿ ಮಣ್ಣಿನ ತೇವಾಂಶ ಬೇಗ ಕಡಿಮೆಯಾಗಬಹುದು.",
            "rain_title": "ಗಮನಾರ್ಹ ಇತ್ತೀಚಿನ ಮಳೆ",
            "rain_message": "ಇತ್ತೀಚೆಗೆ {value} ಮಿ.ಮೀ. ಮಳೆಯಾಗಿದೆ. ನೀರು ಹಾಕುವ ಮೊದಲು ಮಣ್ಣಿನ ತೇವಾಂಶವನ್ನು ಪರಿಶೀಲಿಸಿ.",
        },
        "notes": [
            "ಮಣ್ಣಿನ ತೇವಾಂಶದ ಮಿತಿಗಳು (<=30%, 31–60%, >60%) ಪ್ರಾಥಮಿಕ ಪ್ರದರ್ಶನ ಮೌಲ್ಯಗಳಾಗಿವೆ.",
            "ಹೊಲದಲ್ಲಿ ಬಳಸುವ ಮೊದಲು ಸೆನ್ಸರ್ ಮಾಪನಾಂಕ ನಿರ್ಣಯ ಅಗತ್ಯವಿದೆ.",
            "NPK ಮೌಲ್ಯಗಳನ್ನು ಭೌತಿಕ ಸೆನ್ಸರ್ ಓದುವುದಿಲ್ಲ — ಕೃಷಿ ಪ್ರಯೋಗಾಲಯದ ಮಣ್ಣಿನ ವರದಿಗಳನ್ನು ಬಳಸಬೇಕು.",
            "ಸ್ವಯಂಚಾಲಿತ ರಿಲೇ ಮತ್ತು ಪಂಪ್ ನಿಯಂತ್ರಣ ಇನ್ನೂ ಅಳವಡಿಸಲಾಗಿಲ್ಲ. ಇದು ಸಲಹೆ ನೀಡುವ ವ್ಯವಸ್ಥೆ ಮಾತ್ರ.",
            "ಬೆಳೆಯ ಹಂತಗಳು ಮತ್ತು ನೀರಾವರಿ ಎಚ್ಚರಿಕೆಗಳು ಮಾರ್ಗದರ್ಶನ ಮಾತ್ರ; ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆಗೆ ಪರ್ಯಾಯವಲ್ಲ.",
        ],
    },

    "hi": {
        "low": "मिट्टी में नमी कम है",
        "moderate": "मिट्टी में नमी मध्यम है",
        "high": "मिट्टी में नमी अधिक है",
        "critical": "पानी के प्रति संवेदनशील महत्वपूर्ण विकास चरण",
        "standard": "सामान्य निगरानी चरण",
        "soil": {
            "sandy": "रेतीली मिट्टी से पानी जल्दी निकलता है। नमी की नियमित जाँच करें।",
            "clay": "चिकनी मिट्टी पानी को अधिक समय तक रोकती है। अधिक सिंचाई से बचें।",
            "silty": "गाद वाली मिट्टी सामान्यतः रेतीली मिट्टी से अधिक नमी रोकती है।",
            "loamy": "दोमट मिट्टी पानी रोकने और निकालने में अच्छा संतुलन देती है।",
            "peaty": "पीट मिट्टी काफी नमी रोक सकती है।",
            "chalky": "चूने वाली मिट्टी से पानी जल्दी निकल सकता है। नमी की जाँच करें।",
        },
        "stage": {
            "germination": "बीज अंकुरण के दौरान मिट्टी की नमी पर ध्यान दें।",
            "nursery": "पौध तैयार होने के दौरान पानी की निगरानी करें।",
            "transplanting": "रोपाई के बाद उचित नमी बनाए रखें।",
            "vegetative": "पौधे की वृद्धि के दौरान पानी की उपलब्धता देखें।",
            "tillering": "कल्ले निकलने के दौरान नमी की निगरानी करें।",
            "crown root initiation": "जड़ों के विकास के दौरान नमी पर ध्यान दें।",
            "stem elongation": "तने की वृद्धि के दौरान पानी की निगरानी करें।",
            "ear emergence": "फसल की वृद्धि और मिट्टी की नमी देखें।",
            "booting": "फूल आने से पहले पानी की स्थिति देखें।",
            "flowering": "फूल आने के दौरान पानी की उपलब्धता पर विशेष ध्यान दें।",
            "pegging": "पेगिंग के दौरान मिट्टी की नमी देखें।",
            "pod development": "फलियों के विकास के दौरान पानी की निगरानी करें।",
            "pod formation": "फली बनने के दौरान नमी देखें।",
            "panicle initiation": "बालियाँ बनने के दौरान पानी की निगरानी करें।",
            "tasseling": "टैसलिंग के दौरान नमी देखें।",
            "silking": "सिल्किंग के दौरान पानी की उपलब्धता पर ध्यान दें।",
            "grain filling": "दाना भरने के दौरान पानी की निगरानी करें।",
            "seed filling": "बीज भरने के दौरान नमी देखें।",
            "bud formation": "कली बनने के दौरान नमी देखें।",
            "capsule formation": "कैप्सूल बनने के दौरान नमी देखें।",
            "grand growth": "तेजी से फसल बढ़ने के दौरान पानी की निगरानी करें।",
            "square formation": "स्क्वायर बनने के दौरान नमी देखें।",
            "boll development": "कपास के टिंडे के विकास के दौरान नमी देखें।",
            "fruit development": "फल के विकास के दौरान नमी देखें।",
            "bunch development": "गुच्छे के विकास के दौरान नमी देखें।",
            "berry development": "बेरी के विकास के दौरान नमी देखें।",
            "nut development": "फल/गिरी के विकास के दौरान नमी देखें।",
            "branching": "शाखाओं के विकास के दौरान नमी देखें।",
            "establishment": "फसल की स्थापना के दौरान नमी देखें।",
            "dormancy": "सुप्तावस्था के दौरान फसल की स्थिति देखें।",
            "bud development": "कली के विकास के दौरान नमी देखें।",
            "maturity": "फसल की परिपक्वता जाँचें और अनावश्यक सिंचाई से बचें।",
        },
        "priority_message": {
            True: "महत्वपूर्ण: यह पानी के प्रति संवेदनशील विकास चरण है। मिट्टी की नमी पर विशेष ध्यान दें।",
            False: "इस चरण में मिट्टी की नमी की निगरानी जारी रखें।",
        },
        "summary": {
            "rain_low": "हाल ही में बारिश हुई है। सिंचाई से पहले मिट्टी की नमी दोबारा जाँचें।",
            "low": "सिंचाई की आवश्यकता हो सकती है। फसल की पानी की जरूरत जाँचें।",
            "moderate": "मिट्टी की नमी की निगरानी जारी रखें।",
            "high": "तुरंत सिंचाई की आवश्यकता नहीं है। मिट्टी की स्थिति देखते रहें।",
        },
        "steps": {
            "rain": "हाल की बारिश 10 मिमी या उससे अधिक दर्ज की गई है।",
            "recheck": "सिंचाई शुरू करने से पहले मिट्टी की नमी दोबारा जाँचें।",
            "low": "मिट्टी की नमी प्रारंभिक 30% सीमा से कम या बराबर है।",
            "verify": "सिंचाई की आवश्यकता हो सकती है — खेत की स्थिति स्वयं जाँचें।",
            "requirements": "पानी देने से पहले फसल की पानी की जरूरत जाँचें।",
            "moderate": "नमी प्रारंभिक मध्यम सीमा (31%–60%) में है।",
            "monitor": "मिट्टी की नमी और आने वाले मौसम पर नज़र रखें।",
            "high": "मिट्टी की नमी प्रारंभिक 60% सीमा से अधिक है।",
            "none": "तुरंत सिंचाई की आवश्यकता नहीं है।",
            "drainage": "मिट्टी की स्थिति और जल निकासी पर नज़र रखें।",
        },
        "alerts": {
            "temperature_title": "उच्च तापमान चेतावनी",
            "temperature_message": "तापमान {value}°C है (>= 35°C)। फसल पर गर्मी के तनाव और नमी की कमी पर ध्यान दें।",
            "humidity_title": "कम वायुमंडलीय आर्द्रता",
            "humidity_message": "आर्द्रता {value}% है (< 30%)। वाष्पीकरण बढ़ने से मिट्टी की नमी जल्दी कम हो सकती है।",
            "rain_title": "हाल की महत्वपूर्ण बारिश",
            "rain_message": "हाल में {value} मिमी बारिश दर्ज हुई है। पानी देने से पहले मिट्टी की नमी जाँचें।",
        },
        "notes": [
            "मिट्टी की नमी की सीमाएँ (<=30%, 31–60%, >60%) प्रारंभिक प्रदर्शन मान हैं।",
            "खेत में उपयोग से पहले सेंसर का कैलिब्रेशन आवश्यक है।",
            "NPK मान किसी भौतिक सेंसर से नहीं पढ़े जाते — कृषि प्रयोगशाला की मिट्टी रिपोर्ट का उपयोग करें।",
            "स्वचालित रिले और पंप नियंत्रण अभी लागू नहीं हैं। यह केवल सलाह देने वाली प्रणाली है।",
            "फसल के चरण और सिंचाई अलर्ट मार्गदर्शन हैं, कृषि विशेषज्ञ की सलाह का विकल्प नहीं।",
        ],
    },

    "te": {
        "low": "నేలలో తేమ తక్కువగా ఉంది",
        "moderate": "నేలలో తేమ మధ్యస్థంగా ఉంది",
        "high": "నేలలో తేమ ఎక్కువగా ఉంది",
        "critical": "నీటికి సున్నితమైన కీలక పెరుగుదల దశ",
        "standard": "సాధారణ పర్యవేక్షణ దశ",
        "soil": {
            "sandy": "ఇసుక నేలలో నీరు త్వరగా దిగిపోతుంది. తేమను క్రమం తప్పకుండా పరిశీలించండి.",
            "clay": "బంకమట్టి నీటిని ఎక్కువసేపు నిల్వ ఉంచుతుంది. అధిక నీటిపారుదలను నివారించండి.",
            "silty": "సిల్ట్ నేల సాధారణంగా ఇసుక నేల కంటే ఎక్కువ తేమను నిల్వ ఉంచుతుంది.",
            "loamy": "లోమీ నేల నీటి నిల్వ మరియు నీటి ప్రవాహం మధ్య మంచి సమతుల్యతను అందిస్తుంది.",
            "peaty": "పీట్ నేల ఎక్కువ తేమను నిల్వ ఉంచగలదు.",
            "chalky": "సున్నపు నేలలో నీరు త్వరగా దిగిపోవచ్చు. తేమను పరిశీలించండి.",
        },
        "stage": {
            "germination": "విత్తనం మొలకెత్తే సమయంలో నేల తేమను పరిశీలించండి.",
            "nursery": "మొక్కల పెరుగుదల సమయంలో నీటిని గమనించండి.",
            "transplanting": "నాటిన తర్వాత తగిన తేమను కొనసాగించండి.",
            "vegetative": "మొక్క పెరుగుదల సమయంలో నీటి లభ్యతను గమనించండి.",
            "tillering": "పిలకలు వచ్చే సమయంలో తేమను పరిశీలించండి.",
            "crown root initiation": "వేర్లు ఏర్పడే సమయంలో తేమపై శ్రద్ధ పెట్టండి.",
            "stem elongation": "కాండం పెరుగుదల సమయంలో నీటిని గమనించండి.",
            "ear emergence": "పంట పెరుగుదల మరియు నేల తేమను పరిశీలించండి.",
            "booting": "పుష్పించే ముందు నీటిని పరిశీలించండి.",
            "flowering": "పుష్పించే సమయంలో నీటి లభ్యతపై ప్రత్యేక శ్రద్ధ పెట్టండి.",
            "pegging": "పెగ్గింగ్ దశలో నేల తేమను పరిశీలించండి.",
            "pod development": "కాయల పెరుగుదల సమయంలో నీటిని గమనించండి.",
            "pod formation": "కాయలు ఏర్పడే సమయంలో తేమను పరిశీలించండి.",
            "panicle initiation": "కంకులు ఏర్పడే సమయంలో నీటిని గమనించండి.",
            "tasseling": "టాసెలింగ్ సమయంలో తేమను పరిశీలించండి.",
            "silking": "సిల్కింగ్ సమయంలో నీటి లభ్యతపై శ్రద్ధ పెట్టండి.",
            "grain filling": "గింజలు నిండే సమయంలో నీటిని గమనించండి.",
            "seed filling": "విత్తనాలు నిండే సమయంలో తేమను పరిశీలించండి.",
            "bud formation": "మొగ్గలు ఏర్పడే సమయంలో తేమను గమనించండి.",
            "capsule formation": "క్యాప్సూల్ ఏర్పడే సమయంలో తేమను పరిశీలించండి.",
            "grand growth": "పంట వేగంగా పెరిగే సమయంలో నీటిని గమనించండి.",
            "square formation": "స్క్వేర్ ఏర్పడే సమయంలో తేమను పరిశీలించండి.",
            "boll development": "పత్తి కాయ పెరుగుదల సమయంలో తేమను గమనించండి.",
            "fruit development": "పండ్ల పెరుగుదల సమయంలో తేమను పరిశీలించండి.",
            "bunch development": "గెల పెరుగుదల సమయంలో తేమను గమనించండి.",
            "berry development": "బెర్రీ పెరుగుదల సమయంలో తేమను పరిశీలించండి.",
            "nut development": "కాయ పెరుగుదల సమయంలో తేమను గమనించండి.",
            "branching": "కొమ్మల పెరుగుదల సమయంలో తేమను పరిశీలించండి.",
            "establishment": "పంట స్థాపన సమయంలో తేమను గమనించండి.",
            "dormancy": "నిద్రావస్థలో పంట స్థితిని పరిశీలించండి.",
            "bud development": "మొగ్గల పెరుగుదల సమయంలో తేమను పరిశీలించండి.",
            "maturity": "పంట పరిపక్వతను పరిశీలించి, అనవసర నీటిపారుదలను నివారించండి.",
        },
        "priority_message": {
            True: "ముఖ్యం: ఇది నీటికి సున్నితమైన కీలక పెరుగుదల దశ. నేల తేమపై ప్రత్యేక శ్రద్ధ పెట్టండి.",
            False: "ఈ దశలో నేల తేమను నిరంతరం పరిశీలించండి.",
        },
        "summary": {
            "rain_low": "ఇటీవల వర్షం నమోదైంది. నీటిపారుదల ముందు నేల తేమను మళ్లీ పరిశీలించండి.",
            "low": "నీటిపారుదల అవసరం కావచ్చు. పంటకు అవసరమైన నీటి పరిమాణాన్ని పరిశీలించండి.",
            "moderate": "నేల తేమను నిరంతరం గమనించండి.",
            "high": "వెంటనే నీటిపారుదల అవసరం లేదు. నేల పరిస్థితిని గమనించండి.",
        },
        "steps": {
            "rain": "ఇటీవలి వర్షపాతం 10 మి.మీ. లేదా అంతకంటే ఎక్కువగా నమోదు చేయబడింది.",
            "recheck": "నీటిపారుదల ప్రారంభించే ముందు నేల తేమను మళ్లీ పరిశీలించండి.",
            "low": "నేల తేమ ప్రాథమిక 30% పరిమితి కంటే తక్కువగా లేదా సమానంగా ఉంది.",
            "verify": "నీటిపారుదల అవసరం కావచ్చు — పొలం పరిస్థితిని స్వయంగా పరిశీలించండి.",
            "requirements": "నీరు పెట్టే ముందు పంటకు అవసరమైన నీటి పరిమాణాన్ని పరిశీలించండి.",
            "moderate": "తేమ ప్రాథమిక మధ్యస్థ స్థాయిలో ఉంది (31%–60%).",
            "monitor": "నేల తేమ మరియు రాబోయే వాతావరణాన్ని గమనించండి.",
            "high": "నేల తేమ ప్రాథమిక 60% పరిమితిని మించింది.",
            "none": "వెంటనే నీటిపారుదల అవసరం లేదు.",
            "drainage": "నేల పరిస్థితి మరియు నీటి పారుదలను గమనించండి.",
        },
        "alerts": {
            "temperature_title": "అధిక ఉష్ణోగ్రత హెచ్చరిక",
            "temperature_message": "ఉష్ణోగ్రత {value}°C ఉంది (>= 35°C). పంటపై వేడి ఒత్తిడి మరియు తేమ నష్టాన్ని గమనించండి.",
            "humidity_title": "తక్కువ వాతావరణ ఆర్ద్రత",
            "humidity_message": "ఆర్ద్రత {value}% ఉంది (< 30%). ఆవిరీభవనం పెరిగి నేల తేమ త్వరగా తగ్గవచ్చు.",
            "rain_title": "గణనీయమైన ఇటీవలి వర్షపాతం",
            "rain_message": "ఇటీవల {value} మి.మీ. వర్షపాతం నమోదైంది. నీరు పెట్టే ముందు నేల తేమను పరిశీలించండి.",
        },
        "notes": [
            "నేల తేమ పరిమితులు (<=30%, 31–60%, >60%) ప్రాథమిక ప్రదర్శన విలువలు.",
            "పొలంలో ఉపయోగించే ముందు సెన్సార్ కాలిబ్రేషన్ అవసరం.",
            "NPK విలువలను భౌతిక సెన్సార్ చదవదు — వ్యవసాయ ప్రయోగశాల నేల నివేదికలను ఉపయోగించాలి.",
            "ఆటోమేటిక్ రిలే మరియు పంప్ నియంత్రణ ఇంకా అమలు కాలేదు. ఇది సలహా ఇచ్చే వ్యవస్థ మాత్రమే.",
            "పంట దశలు మరియు నీటిపారుదల హెచ్చరికలు మార్గదర్శకాలు మాత్రమే; వ్యవసాయ నిపుణుల సలహాకు ప్రత్యామ్నాయం కావు.",
        ],
    },

    "ta": {
        "low": "மண்ணின் ஈரப்பதம் குறைவாக உள்ளது",
        "moderate": "மண்ணின் ஈரப்பதம் மிதமாக உள்ளது",
        "high": "மண்ணின் ஈரப்பதம் அதிகமாக உள்ளது",
        "critical": "நீருக்கு முக்கியமான உணர்திறன் கொண்ட வளர்ச்சி நிலை",
        "standard": "வழக்கமான கண்காணிப்பு நிலை",
        "soil": {
            "sandy": "மணல் மண்ணில் நீர் விரைவாக வடிந்துவிடும். ஈரப்பதத்தைத் தொடர்ந்து கண்காணிக்கவும்.",
            "clay": "களிமண் நீரை நீண்ட நேரம் தக்கவைக்கும். அதிகப்படியான பாசனத்தைத் தவிர்க்கவும்.",
            "silty": "வண்டல் மண் பொதுவாக மணல் மண்ணைவிட அதிக ஈரப்பதத்தைத் தக்கவைக்கும்.",
            "loamy": "களிமண் கலந்த மண்வகை நீர் தக்கவைப்பு மற்றும் வடிகால் இடையே நல்ல சமநிலையை வழங்கும்.",
            "peaty": "கரிம மண் அதிக ஈரப்பதத்தைத் தக்கவைக்கக்கூடும்.",
            "chalky": "சுண்ணாம்பு மண்ணில் நீர் விரைவாக வடிந்துவிடலாம். ஈரப்பதத்தைச் சரிபார்க்கவும்.",
        },
        "stage": {
            "germination": "விதை முளைக்கும் போது மண்ணின் ஈரப்பதத்தைக் கண்காணிக்கவும்.",
            "nursery": "நாற்று வளர்ச்சியின் போது நீரைக் கண்காணிக்கவும்.",
            "transplanting": "நடவு செய்த பிறகு சரியான ஈரப்பதத்தைப் பராமரிக்கவும்.",
            "vegetative": "தாவர வளர்ச்சியின் போது நீர் கிடைப்பதைப் பார்க்கவும்.",
            "tillering": "தூர் வளர்ச்சியின் போது ஈரப்பதத்தைக் கண்காணிக்கவும்.",
            "crown root initiation": "வேர் உருவாகும் போது ஈரப்பதத்தில் கவனம் செலுத்தவும்.",
            "stem elongation": "தண்டு வளர்ச்சியின் போது நீரைக் கண்காணிக்கவும்.",
            "ear emergence": "பயிர் வளர்ச்சி மற்றும் மண்ணின் ஈரப்பதத்தைக் கண்காணிக்கவும்.",
            "booting": "பூக்கும் முன் நீர் நிலையைச் சரிபார்க்கவும்.",
            "flowering": "பூக்கும் காலத்தில் நீர் கிடைப்பதில் சிறப்பு கவனம் செலுத்தவும்.",
            "pegging": "பெக்கிங் நிலையில் மண்ணின் ஈரப்பதத்தைக் கண்காணிக்கவும்.",
            "pod development": "காய் வளர்ச்சியின் போது நீரைக் கண்காணிக்கவும்.",
            "pod formation": "காய் உருவாகும் போது ஈரப்பதத்தைச் சரிபார்க்கவும்.",
            "panicle initiation": "கதிர் உருவாகும் போது நீரைக் கண்காணிக்கவும்.",
            "tasseling": "கதிர் வெளிவரும் நிலையில் ஈரப்பதத்தைச் சரிபார்க்கவும்.",
            "silking": "சில்க்கிங் நிலையில் நீர் கிடைப்பதில் கவனம் செலுத்தவும்.",
            "grain filling": "தானியம் நிரம்பும் போது நீரைக் கண்காணிக்கவும்.",
            "seed filling": "விதை நிரம்பும் போது ஈரப்பதத்தைச் சரிபார்க்கவும்.",
            "bud formation": "மொட்டு உருவாகும் போது ஈரப்பதத்தைக் கண்காணிக்கவும்.",
            "capsule formation": "காய்க்கூடு உருவாகும் போது ஈரப்பதத்தைச் சரிபார்க்கவும்.",
            "grand growth": "பயிர் வேகமாக வளரும் போது நீரைக் கண்காணிக்கவும்.",
            "square formation": "சதுர மொட்டு உருவாகும் போது ஈரப்பதத்தைச் சரிபார்க்கவும்.",
            "boll development": "பருத்திக் காய் வளர்ச்சியின் போது ஈரப்பதத்தைக் கண்காணிக்கவும்.",
            "fruit development": "பழ வளர்ச்சியின் போது ஈரப்பதத்தைச் சரிபார்க்கவும்.",
            "bunch development": "குலை வளர்ச்சியின் போது ஈரப்பதத்தைக் கண்காணிக்கவும்.",
            "berry development": "பெர்ரி வளர்ச்சியின் போது ஈரப்பதத்தைச் சரிபார்க்கவும்.",
            "nut development": "காய் வளர்ச்சியின் போது ஈரப்பதத்தைக் கண்காணிக்கவும்.",
            "branching": "கிளைகள் வளரும் போது ஈரப்பதத்தைச் சரிபார்க்கவும்.",
            "establishment": "பயிர் நிலைபெறும் போது ஈரப்பதத்தைக் கண்காணிக்கவும்.",
            "dormancy": "ஓய்வு நிலையில் பயிரின் நிலையைப் பார்க்கவும்.",
            "bud development": "மொட்டு வளர்ச்சியின் போது ஈரப்பதத்தைச் சரிபார்க்கவும்.",
            "maturity": "பயிரின் முதிர்ச்சியைச் சரிபார்த்து தேவையற்ற பாசனத்தைத் தவிர்க்கவும்.",
        },
        "priority_message": {
            True: "முக்கியம்: இது நீருக்கு அதிக உணர்திறன் கொண்ட வளர்ச்சி நிலை. மண்ணின் ஈரப்பதத்தில் சிறப்பு கவனம் செலுத்தவும்.",
            False: "இந்த நிலையில் மண்ணின் ஈரப்பதத்தைத் தொடர்ந்து கண்காணிக்கவும்.",
        },
        "summary": {
            "rain_low": "சமீபத்தில் மழை பெய்துள்ளது. பாசனத்திற்கு முன் மண்ணின் ஈரப்பதத்தை மீண்டும் சரிபார்க்கவும்.",
            "low": "பாசனம் தேவைப்படலாம். பயிரின் நீர் தேவையைச் சரிபார்க்கவும்.",
            "moderate": "மண்ணின் ஈரப்பதத்தைத் தொடர்ந்து கண்காணிக்கவும்.",
            "high": "உடனடி பாசனம் தேவையில்லை. மண்ணின் நிலையைத் தொடர்ந்து கவனிக்கவும்.",
        },
        "steps": {
            "rain": "சமீபத்திய மழை 10 மி.மீ. அல்லது அதற்கு மேல் பதிவாகியுள்ளது.",
            "recheck": "பாசனத்தைத் தொடங்கும் முன் மண்ணின் ஈரப்பதத்தை மீண்டும் சரிபார்க்கவும்.",
            "low": "மண்ணின் ஈரப்பதம் ஆரம்பகட்ட 30% வரம்பிற்குக் குறைவாக அல்லது சமமாக உள்ளது.",
            "verify": "பாசனம் தேவைப்படலாம் — வயலின் நிலையை நேரடியாகச் சரிபார்க்கவும்.",
            "requirements": "நீர் பாய்ச்சுவதற்கு முன் பயிரின் நீர் தேவையைச் சரிபார்க்கவும்.",
            "moderate": "ஈரப்பதம் ஆரம்பகட்ட மிதமான வரம்பில் உள்ளது (31%–60%).",
            "monitor": "மண்ணின் ஈரப்பதம் மற்றும் வரவிருக்கும் வானிலையைக் கண்காணிக்கவும்.",
            "high": "மண்ணின் ஈரப்பதம் ஆரம்பகட்ட 60% வரம்பை விட அதிகமாக உள்ளது.",
            "none": "உடனடி பாசனம் தேவையில்லை.",
            "drainage": "மண்ணின் நிலை மற்றும் நீர் வடிகாலைக் கண்காணிக்கவும்.",
        },
        "alerts": {
            "temperature_title": "அதிக வெப்பநிலை எச்சரிக்கை",
            "temperature_message": "வெப்பநிலை {value}°C ஆக உள்ளது (>= 35°C). பயிரின் வெப்ப அழுத்தம் மற்றும் ஈரப்பத இழப்பைக் கண்காணிக்கவும்.",
            "humidity_title": "குறைந்த வளிமண்டல ஈரப்பதம்",
            "humidity_message": "ஈரப்பதம் {value}% ஆக உள்ளது (< 30%). ஆவியாதல் அதிகரிப்பதால் மண்ணின் ஈரப்பதம் விரைவாகக் குறையலாம்.",
            "rain_title": "குறிப்பிடத்தக்க சமீபத்திய மழை",
            "rain_message": "சமீபத்தில் {value} மி.மீ. மழை பதிவாகியுள்ளது. நீர் பாய்ச்சுவதற்கு முன் மண்ணின் ஈரப்பதத்தைச் சரிபார்க்கவும்.",
        },
        "notes": [
            "மண்ணின் ஈரப்பத வரம்புகள் (<=30%, 31–60%, >60%) ஆரம்பகட்ட விளக்க மதிப்புகள்.",
            "வயலில் பயன்படுத்துவதற்கு முன் சென்சார் அளவுத்திருத்தம் அவசியம்.",
            "NPK மதிப்புகள் எந்த இயற்பியல் சென்சாராலும் படிக்கப்படுவதில்லை — வேளாண் ஆய்வக மண் அறிக்கைகளைப் பயன்படுத்த வேண்டும்.",
            "தானியங்கி ரிலே மற்றும் பம்ப் கட்டுப்பாடு இன்னும் செயல்படுத்தப்படவில்லை. இது ஆலோசனை வழங்கும் அமைப்பு மட்டுமே.",
            "பயிர் நிலைகள் மற்றும் பாசன எச்சரிக்கைகள் வழிகாட்டுதல்கள் மட்டுமே; வேளாண் நிபுணர் ஆலோசனைக்கு மாற்றாகாது.",
        ],
    },
}


def localize_irrigation_result(result, language="en"):
    """Translate report text while preserving canonical crop/soil/stage values."""
    lang = language if language in TRANSLATIONS else "en"
    t = TRANSLATIONS[lang]

    result = dict(result)

    moisture = result.get("moisture", 0)
    rainfall = result.get("rainfall", 0)
    temperature = result.get("temperature")
    humidity = result.get("humidity")
    critical = result.get("is_critical_stage", False)

    if moisture <= 30:
        condition_key = "low"
        if rainfall >= 10:
            summary_key = "rain_low"
            step_keys = ["rain", "recheck"]
        else:
            summary_key = "low"
            step_keys = ["low", "verify", "requirements"]
    elif moisture <= 60:
        condition_key = "moderate"
        summary_key = "moderate"
        step_keys = ["moderate", "monitor"]
    else:
        condition_key = "high"
        summary_key = "high"
        step_keys = ["high", "none", "drainage"]

    crop = result.get("crop", "")
    soil = result.get("soil_type", "")
    stage = result.get("growth_stage", "")

    result["condition_label"] = t[condition_key]
    result["recommendation_summary"] = t["summary"][summary_key]
    result["soil_advice"] = t["soil"].get(soil, result.get("soil_advice", ""))
    result["stage_advice"] = t["stage"].get(stage, result.get("stage_advice", ""))
    result["priority_label"] = t["critical"] if critical else t["standard"]
    result["priority_message"] = t["priority_message"][bool(critical)]
    result["recommendation_steps"] = [t["steps"][key] for key in step_keys]
    result["notes"] = t["notes"]

    alerts = []
    if temperature is not None and temperature >= 35:
        alerts.append({
            "level": "warning",
            "title": t["alerts"]["temperature_title"],
            "message": t["alerts"]["temperature_message"].format(value=temperature),
        })
    if humidity is not None and humidity < 30:
        alerts.append({
            "level": "warning",
            "title": t["alerts"]["humidity_title"],
            "message": t["alerts"]["humidity_message"].format(value=humidity),
        })
    if rainfall >= 10:
        alerts.append({
            "level": "info",
            "title": t["alerts"]["rain_title"],
            "message": t["alerts"]["rain_message"].format(value=rainfall),
        })

    result["alerts"] = alerts
    return result
