"""
AgriSense – AI-Based Smart Agriculture System (Flask Web Backend)
-----------------------------------------------------------------
Run with:
    python app.py
"""

import os
import hmac
from functools import wraps

from flask import (
    Flask, jsonify, redirect, render_template,
    request, session, url_for
)

import database
from crop_service import get_dataset_summary, recommend_crop
from irrigation_service import (
    analyze_irrigation,
    get_irrigation_metadata,
    list_serial_ports,
    read_esp32_sensors,
)
from price_service import get_price_options, predict_price

app = Flask(__name__)

secret_key = os.environ.get("AGRISENSE_SECRET_KEY")
if not secret_key:
    raise RuntimeError("Please set AGRISENSE_SECRET_KEY before starting AgriSense.")

app.secret_key = secret_key
database.init_db()


# ==========================================
# HELPERS & CONTEXT PROCESSOR
# ==========================================

def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return database.get_user_by_id(user_id)


def login_required_api(view_func):
    """Require authentication for protected JSON API actions."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return jsonify({
                "success": False,
                "error": "Please log in or register to perform this action.",
                "requires_auth": True,
            }), 401
        return view_func(*args, **kwargs)
    return wrapped


@app.context_processor
def inject_global_context():
    user = get_current_user()
    return {
        "current_user": user,
        "is_guest": user is None,
    }


def _parse_float(data, key, minimum=None, maximum=None, required=True):
    raw = data.get(key)

    if raw is None or str(raw).strip() == "":
        if not required:
            return None, None
        return None, f"{key} is required."

    try:
        val = float(raw)
    except (ValueError, TypeError):
        return None, f"{key} must be a valid number."

    if minimum is not None and val < minimum:
        return None, f"{key} must be at least {minimum}."

    if maximum is not None and val > maximum:
        return None, f"{key} must be at most {maximum}."

    return val, None


# ==========================================
# PAGE ROUTES
# ==========================================

@app.route("/")
def welcome():
    dataset = get_dataset_summary()
    counts = database.get_dashboard_counts()

    return render_template(
        "welcome.html",
        dataset=dataset,
        counts=counts,
    )


@app.route("/guest")
def continue_as_guest():
    session.pop("user_id", None)
    session["is_guest"] = True
    return redirect(url_for("dashboard"))


@app.route("/auth")
def auth_page():
    mode = request.args.get("mode", "login")
    next_url = request.args.get("next", url_for("dashboard"))

    if mode not in ("login", "register"):
        mode = "login"

    if not next_url.startswith("/"):
        next_url = url_for("dashboard")

    return render_template("auth.html", mode=mode, next_url=next_url)


@app.route("/dashboard")
def dashboard():
    dataset = get_dataset_summary()
    counts = database.get_dashboard_counts()
    latest_sensor = database.get_latest_sensor_reading()
    recent_predictions = database.get_recent_predictions(limit=5)
    recent_irrigation = database.get_recent_irrigation_logs(limit=5)
    serial_ports = list_serial_ports()

    return render_template(
        "dashboard.html",
        active_page="dashboard",
        dataset=dataset,
        counts=counts,
        latest_sensor=latest_sensor,
        recent_predictions=recent_predictions,
        recent_irrigation=recent_irrigation,
        serial_ports=serial_ports,
    )


@app.route("/crop-recommendation")
def crop_page():
    dataset = get_dataset_summary()
    recent_predictions = database.get_recent_predictions(limit=6)

    return render_template(
        "crop.html",
        active_page="crop",
        dataset=dataset,
        recent_predictions=recent_predictions,
    )


@app.route("/smart-irrigation")
def irrigation_page():
    metadata = get_irrigation_metadata()
    latest_sensor = database.get_latest_sensor_reading()
    recent_logs = database.get_recent_irrigation_logs(limit=6)

    return render_template(
        "irrigation.html",
        active_page="irrigation",
        metadata=metadata,
        latest_sensor=latest_sensor,
        recent_logs=recent_logs,
    )


@app.route("/marketplace")
def marketplace_page():
    user = get_current_user()

    listings = database.get_listings(
        status="available",
        include_contact=(user is not None),
    )

    my_listings = []
    received_inquiries = []
    sent_inquiries = []

    if user:
        all_listings = database.get_listings(
            status="all",
            include_contact=True,
        )

        my_listings = [
            item for item in all_listings
            if item["user_id"] == user["id"]
        ]

        received_inquiries, sent_inquiries = (
            database.get_inquiries_for_user(user["id"])
        )

    return render_template(
        "marketplace.html",
        active_page="marketplace",
        listings=listings,
        my_listings=my_listings,
        received_inquiries=received_inquiries,
        sent_inquiries=sent_inquiries,
    )


@app.route("/price-prediction")
def prices_page():
    dataset = get_dataset_summary()

    return render_template(
        "prices.html",
        active_page="prices",
        crops=dataset["crops"],
    )


@app.route("/assistant")
def assistant_page():
    dataset = get_dataset_summary()

    return render_template(
        "assistant.html",
        active_page="assistant",
        dataset=dataset,
    )


# ==========================================
# AUTHENTICATION API
# ==========================================

@app.route("/api/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or request.form

    user, error = database.create_user(
        full_name=data.get("full_name", ""),
        email=data.get("email", ""),
        password=data.get("password", ""),
        role=data.get("role", "farmer"),
        phone=data.get("phone", ""),
        location=data.get("location", ""),
    )

    if error:
        return jsonify({"success": False, "error": error}), 400

    session["user_id"] = user["id"]
    session["is_guest"] = False

    return jsonify({"success": True, "user": user})


@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or request.form

    email = data.get("email", "")
    password = data.get("password", "")

    user = database.authenticate_user(email, password)

    if not user:
        return jsonify({
            "success": False,
            "error": "Invalid email or password."
        }), 401

    session["user_id"] = user["id"]
    session["is_guest"] = False

    return jsonify({"success": True, "user": user})


@app.route("/api/auth/logout", methods=["POST", "GET"])
def api_logout():
    session.clear()

    if request.method == "GET":
        return redirect(url_for("welcome"))

    return jsonify({"success": True})


@app.route("/api/auth/me")
def api_me():
    user = get_current_user()

    return jsonify({
        "authenticated": user is not None,
        "user": user,
    })


# ==========================================
# AI CROP RECOMMENDATION API
# ==========================================

@app.route("/api/dataset-summary")
def api_dataset_summary():
    return jsonify({
        "success": True,
        "data": get_dataset_summary()
    })


@app.route("/api/predict-crop", methods=["POST"])
def api_predict_crop():
    data = request.get_json(silent=True) or {}

    bounds = {
        "N": (0, 200),
        "P": (0, 200),
        "K": (0, 250),
        "temperature": (-10, 60),
        "humidity": (0, 100),
        "ph": (0, 14),
        "rainfall": (0, 500),
    }

    values = {}

    for key, (low, high) in bounds.items():
        val, err = _parse_float(
            data,
            key,
            minimum=low,
            maximum=high,
        )

        if err:
            return jsonify({
                "success": False,
                "error": err
            }), 400

        values[key] = val

    try:
        result = recommend_crop(
            values["N"],
            values["P"],
            values["K"],
            values["temperature"],
            values["humidity"],
            values["ph"],
            values["rainfall"],
        )

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": f"Prediction failed while running crop_model.pkl: {exc}",
        }), 500

    input_note = str(
        data.get("input_note", "Manual / Lab input")
    ).strip()[:120]

    database.log_prediction(
        user_id=session.get("user_id"),
        payload=values,
        recommended_crop=result["recommended_crop"],
        confidence=result["confidence"],
        input_note=input_note,
    )

    result["inputs"] = values

    return jsonify({
        "success": True,
        "result": result
    })


# ==========================================
# CROP PRICE ESTIMATION API
# ==========================================

@app.route("/api/price-options")
def api_price_options():
    try:
        return jsonify({
            "success": True,
            "data": get_price_options()
        })
    except Exception:
        app.logger.exception("Could not load price estimation options.")
        return jsonify({
            "success": False,
            "error": "Could not load crop price options."
        }), 500


@app.route("/api/predict-price", methods=["POST"])
def api_predict_price():
    data = request.get_json(silent=True) or {}

    required_fields = ("crop", "state", "market", "date")

    for field in required_fields:
        if not str(data.get(field, "")).strip():
            return jsonify({
                "success": False,
                "error": f"Please provide {field}."
            }), 400

    try:
        result = predict_price(
            crop=data["crop"],
            state=data["state"],
            market=data["market"],
            requested_date=data["date"],
        )

    except Exception:
        app.logger.exception("Price estimation failed.")
        return jsonify({
            "success": False,
            "error": "Price estimation failed. Please check the server logs."
        }), 500

    if not result.get("success"):
        return jsonify(result), 400

    return jsonify(result)


# ==========================================
# SMART IRRIGATION & ESP32 API
# ==========================================

@app.route("/api/irrigation/metadata")
def api_irrigation_metadata():
    return jsonify({
        "success": True,
        "data": get_irrigation_metadata()
    })


@app.route("/api/irrigation/ports")
def api_irrigation_ports():
    return jsonify({
        "success": True,
        "ports": list_serial_ports()
    })


# Existing local ESP32 serial-reading endpoint.
# This works only when Flask runs on the same computer as the ESP32.
@app.route("/api/irrigation/read-esp32", methods=["POST"])
def api_read_esp32():
    data = request.get_json(silent=True) or {}

    port = str(data.get("port", "COM5")).strip() or "COM5"
    baudrate = int(data.get("baudrate", 115200))
    timeout = min(max(int(data.get("timeout", 15)), 5), 35)
    samples = min(max(int(data.get("samples", 5)), 1), 10)

    reading = read_esp32_sensors(
        port=port,
        baudrate=baudrate,
        max_samples=samples,
        timeout_seconds=timeout,
    )

    if reading.get("success"):
        database.log_sensor_reading(reading)
        return jsonify(reading)

    return jsonify(reading), 503


# Receive real ESP32 readings from the laptop bridge.
@app.route("/api/sensors/ingest", methods=["POST"])
def api_sensor_ingest():
    expected_token = os.environ.get("ESP32_INGEST_TOKEN", "")
    supplied_token = request.headers.get("X-ESP32-TOKEN", "")

    if (
        not expected_token
        or not hmac.compare_digest(supplied_token, expected_token)
    ):
        return jsonify({
            "success": False,
            "error": "Unauthorized sensor upload."
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "A JSON reading is required."
        }), 400

    moisture, error = _parse_float(
        data, "moisture", minimum=0, maximum=100
    )
    if error:
        return jsonify({"success": False, "error": error}), 400

    temperature, error = _parse_float(
        data, "temperature", minimum=-10, maximum=60
    )
    if error:
        return jsonify({"success": False, "error": error}), 400

    humidity, error = _parse_float(
        data, "humidity", minimum=0, maximum=100
    )
    if error:
        return jsonify({"success": False, "error": error}), 400

    raw_value = data.get("raw_value")

    if raw_value not in (None, ""):
        try:
            raw_value = int(raw_value)
            if raw_value < 0 or raw_value > 65535:
                raise ValueError
        except (ValueError, TypeError):
            return jsonify({
                "success": False,
                "error": "Invalid raw sensor value."
            }), 400
    else:
        raw_value = None

    reading = {
        "port": "ESP32 via laptop",
        "moisture": moisture,
        "raw_value": raw_value,
        "temperature": temperature,
        "humidity": humidity,
        "moisture_samples": 1,
        "temp_samples": 1,
        "humidity_samples": 1,
    }

    try:
        database.log_sensor_reading(reading)
    except Exception:
        app.logger.exception("Failed to save incoming ESP32 reading.")

        return jsonify({
            "success": False,
            "error": "Could not save sensor reading to the database."
        }), 500

    return jsonify({
        "success": True,
        "message": "Live ESP32 reading saved successfully.",
        "reading": reading,
    }), 201


@app.route("/api/sensors/latest")
def api_sensors_latest():
    try:
        reading = database.get_latest_sensor_reading()

        return jsonify({
            "success": True,
            "reading": reading,
        })

    except Exception:
        app.logger.exception("Could not retrieve latest sensor reading.")

        return jsonify({
            "success": False,
            "error": "Could not retrieve the latest sensor reading."
        }), 500


@app.route("/api/irrigation/analyze", methods=["POST"])
def api_irrigation_analyze():
    data = request.get_json(silent=True) or {}

    crop = data.get("crop", "")
    soil_type = data.get("soil_type", "")
    growth_stage = data.get("growth_stage", "")

    moisture, err = _parse_float(
        data, "moisture", minimum=0, maximum=100
    )
    if err:
        return jsonify({"success": False, "error": err}), 400

    rainfall, err = _parse_float(
        data, "rainfall", minimum=0, maximum=1000
    )
    if err:
        return jsonify({"success": False, "error": err}), 400

    temperature, err = _parse_float(
        data,
        "temperature",
        minimum=-10,
        maximum=60,
        required=False,
    )
    if err:
        return jsonify({"success": False, "error": err}), 400

    humidity, err = _parse_float(
        data,
        "humidity",
        minimum=0,
        maximum=100,
        required=False,
    )
    if err:
        return jsonify({"success": False, "error": err}), 400

    raw_val = data.get("raw_sensor_value")

    try:
        raw_val = int(raw_val) if raw_val not in (None, "") else None
    except (ValueError, TypeError):
        raw_val = None

    result, error = analyze_irrigation(
        crop=crop,
        soil_type=soil_type,
        growth_stage=growth_stage,
        moisture=moisture,
        rainfall=rainfall,
        temperature=temperature,
        humidity=humidity,
        moisture_source=str(
            data.get("moisture_source", "Manual input")
        ).strip()[:60],
        temperature_source=str(
            data.get("temperature_source", "Manual input")
        ).strip()[:60],
        humidity_source=str(
            data.get("humidity_source", "Manual input")
        ).strip()[:60],
        raw_sensor_value=raw_val,
    )

    if error:
        return jsonify({"success": False, "error": error}), 400

    database.log_irrigation_check(session.get("user_id"), result)

    return jsonify({
        "success": True,
        "result": result
    })


# ==========================================
# FARMER MARKETPLACE API
# ==========================================

@app.route("/api/marketplace/listings", methods=["GET"])
def api_get_listings():
    user = get_current_user()

    search = request.args.get("search", "")
    category = request.args.get("category", "all")
    status = request.args.get("status", "available")

    listings = database.get_listings(
        search=search,
        category=category,
        status=status,
        include_contact=(user is not None),
    )

    return jsonify({
        "success": True,
        "listings": listings
    })


@app.route("/api/marketplace/listings", methods=["POST"])
@login_required_api
def api_create_listing():
    data = request.get_json(silent=True) or {}

    crop_name = str(data.get("crop_name", "")).strip()
    location = str(data.get("location", "")).strip()
    category = str(data.get("category", "Grains & Cereals")).strip()
    unit = str(data.get("unit", "quintal")).strip()
    price_unit = str(data.get("price_unit", f"per {unit}")).strip()

    if not crop_name or not location:
        return jsonify({
            "success": False,
            "error": "Crop name and location are required."
        }), 400

    quantity, err = _parse_float(
        data, "quantity", minimum=0.1
    )
    if err:
        return jsonify({"success": False, "error": err}), 400

    expected_price, err = _parse_float(
        data, "expected_price", minimum=1
    )
    if err:
        return jsonify({"success": False, "error": err}), 400

    listing_id = database.create_listing(
        user_id=session["user_id"],
        data={
            "crop_name": crop_name,
            "category": category,
            "quantity": quantity,
            "unit": unit,
            "expected_price": expected_price,
            "price_unit": price_unit,
            "location": location,
            "harvest_date": str(data.get("harvest_date", "")).strip(),
            "quality_grade": str(data.get("quality_grade", "Standard")).strip(),
            "description": str(data.get("description", "")).strip()[:600],
            "contact_phone": str(data.get("contact_phone", "")).strip()[:30],
        },
    )

    return jsonify({
        "success": True,
        "id": listing_id
    }), 201


@app.route("/api/marketplace/listings/<int:listing_id>/status", methods=["PATCH"])
@login_required_api
def api_update_listing_status(listing_id):
    data = request.get_json(silent=True) or {}
    new_status = data.get("status", "")

    changed = database.update_listing_status(
        listing_id,
        session["user_id"],
        new_status,
    )

    if not changed:
        return jsonify({
            "success": False,
            "error": "Listing not found or unauthorized."
        }), 404

    return jsonify({"success": True})


@app.route("/api/marketplace/listings/<int:listing_id>", methods=["DELETE"])
@login_required_api
def api_delete_listing(listing_id):
    deleted = database.delete_listing(
        listing_id,
        session["user_id"],
    )

    if not deleted:
        return jsonify({
            "success": False,
            "error": "Listing not found or unauthorized."
        }), 404

    return jsonify({"success": True})


@app.route("/api/marketplace/listings/<int:listing_id>/inquire", methods=["POST"])
@login_required_api
def api_create_inquiry(listing_id):
    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip()

    if len(message) < 5:
        return jsonify({
            "success": False,
            "error": "Please enter a short message (at least 5 characters)."
        }), 400

    offered_price, err = _parse_float(
        data,
        "offered_price",
        minimum=1,
        required=False,
    )
    if err:
        return jsonify({"success": False, "error": err}), 400

    inquiry_id, error = database.create_inquiry(
        listing_id=listing_id,
        buyer_id=session["user_id"],
        message=message,
        offered_price=offered_price,
        buyer_phone=str(data.get("buyer_phone", "")).strip()[:30],
    )

    if error:
        return jsonify({
            "success": False,
            "error": error
        }), 400

    return jsonify({
        "success": True,
        "id": inquiry_id
    }), 201


@app.route("/api/marketplace/inquiries", methods=["GET"])
@login_required_api
def api_get_inquiries():
    received, sent = database.get_inquiries_for_user(
        session["user_id"]
    )

    return jsonify({
        "success": True,
        "received": received,
        "sent": sent,
    })


# ==========================================
# MULTILINGUAL ASSISTANT
# ==========================================

ASSISTANT_RESPONSES = {
    "en": {
        "banner": "Preview mode — no external AI API is connected yet. Responses below come from local AgriSense project info only.",
        "fallback": (
            "I am currently running in offline preview mode without an external AI API connected. "
            "I can point you to working AgriSense modules right now: AI Crop Recommendation "
            "(22-crop Random Forest model), Smart Irrigation Advisory (ESP32 + DHT11 rules), "
            "and the SQLite Farmer Marketplace. To answer open-ended agronomy questions, "
            "connect an AI API such as Gemini in app.py."
        ),
        "crop": (
            "Your local Random Forest model (predict_crop.py) is active! Open the AI Crop Recommendation "
            "page and enter lab/manual N, P, K, soil pH, temperature, humidity, and rainfall to predict "
            "among 22 crops (99.55% hold-out accuracy on Crop_recommendation.csv)."
        ),
        "irrigation": (
            "Smart Irrigation uses your exact irrigation.py advisory rules: <=30% moisture = Low "
            "(recheck if rainfall >= 10 mm), 31–60% = Moderate, >60% = High. Live readings come only "
            "from your ESP32 + DHT11 via serial (no fake readings). Automatic pump control is not yet implemented."
        ),
        "price": (
            "AgriSense now has an experimental historical mandi-price estimation model for six evaluated "
            "crops in Karnataka. It uses historical data from January 2024 to April 20, 2026. It does not "
            "provide live mandi rates or future price forecasts, and estimates are not guaranteed selling prices."
        ),
        "market": (
            "The Farmer Marketplace is fully connected to SQLite! Guests can browse available crops. "
            "Log in or register to post crops for sale, manage listings, and contact sellers."
        ),
    },
    "kn": {
        "banner": "ಪೂರ್ವವೀಕ್ಷಣೆ ಮೋಡ್ — ಯಾವುದೇ ಬಾಹ್ಯ AI API ಇನ್ನೂ ಸಂಪರ್ಕಗೊಂಡಿಲ್ಲ. ಕೆಳಗಿನ ಉತ್ತರಗಳು ಸ್ಥಳೀಯ AgriSense ಮಾಹಿತಿಯಿಂದ ಮಾತ್ರ ಬರುತ್ತವೆ.",
        "fallback": (
            "ನಾನು ಪ್ರಸ್ತುತ ಆಫ್‌ಲೈನ್ ಪೂರ್ವವೀಕ್ಷಣೆ ಮೋಡ್‌ನಲ್ಲಿ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತಿದ್ದೇನೆ (ಬಾಹ್ಯ AI API ಸಂಪರ್ಕವಾಗಿಲ್ಲ). "
            "ನೀವು ಈಗ AI ಬೆಳೆ ಶಿಫಾರಸು, ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ ಸಲಹೆ (ESP32 + DHT11), ಮತ್ತು ರೈತರ ಮಾರುಕಟ್ಟೆಯನ್ನು "
            "ಬಳಸಬಹುದು. ಮುಕ್ತ ಕೃಷಿ ಪ್ರಶ್ನೆಗಳಿಗೆ app.py ನಲ್ಲಿ AI API ಸಂಪರ್ಕಿಸಿ."
        ),
        "crop": (
            "ನಿಮ್ಮ Random Forest ಬೆಳೆ ಮಾದರಿ (predict_crop.py) ಸಕ್ರಿಯವಾಗಿದೆ! AI ಬೆಳೆ ಶಿಫಾರಸು ಪುಟದಲ್ಲಿ "
            "N, P, K, ಮಣ್ಣಿನ pH, ತಾಪಮಾನ, ಆರ್ದ್ರತೆ ಮತ್ತು ಮಳೆ ಪ್ರಮಾಣವನ್ನು ನಮೂದಿಸಿ 22 ಬೆಳೆಗಳಲ್ಲಿ ಶಿಫಾರಸು ಪಡೆಯಿರಿ."
        ),
        "irrigation": (
            "ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ irrigation.py ನಿಯಮಗಳನ್ನು ಬಳಸುತ್ತದೆ: ತೇವಾಂಶ <=30% ಕಡಿಮೆ, 31–60% ಮಧ್ಯಮ, >60% ಹೆಚ್ಚು. "
            "ESP32 + DHT11 ಮೂಲಕ ನೈಜ ಓದುವಿಕೆಗಳನ್ನು ಮಾತ್ರ ತೋರಿಸಲಾಗುತ್ತದೆ. ಸ್ವಯಂಚಾಲಿತ ಪಂಪ್ ನಿಯಂತ್ರಣ ಇನ್ನೂ ಜಾರಿಯಲ್ಲಿಲ್ಲ."
        ),
        "price": (
            "AgriSense ನಲ್ಲಿ ಈಗ ಕರ್ನಾಟಕದ ಆರು ಆಯ್ದ ಬೆಳೆಗಳಿಗೆ ಐತಿಹಾಸಿಕ ಮಂಡಿ ಬೆಲೆ ಅಂದಾಜು ಮಾದರಿ ಇದೆ. "
            "ಇದು ಜನವರಿ 2024 ರಿಂದ ಏಪ್ರಿಲ್ 20, 2026 ರವರೆಗಿನ ಡೇಟಾವನ್ನು ಬಳಸುತ್ತದೆ. ಇದು ನೇರ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ "
            "ಅಥವಾ ಭವಿಷ್ಯದ ಬೆಲೆ ಮುನ್ಸೂಚನೆ ಅಲ್ಲ; ಅಂದಾಜು ಖಚಿತ ಮಾರಾಟ ಬೆಲೆಯಲ್ಲ."
        ),
        "market": (
            "ರೈತರ ಮಾರುಕಟ್ಟೆ SQLite ಗೆ ಸಂಪರ್ಕಗೊಂಡಿದೆ! ಅತಿಥಿಗಳು ಬೆಳೆಗಳನ್ನು ವೀಕ್ಷಿಸಬಹುದು. ಬೆಳೆ ಮಾರಾಟಕ್ಕೆ ಪೋಸ್ಟ್ ಮಾಡಲು "
            "ಮತ್ತು ಮಾರಾಟಗಾರರನ್ನು ಸಂಪರ್ಕಿಸಲು ದಯವಿಟ್ಟು ಲಾಗಿನ್ ಮಾಡಿ."
        ),
    },
    "hi": {
        "banner": "प्रीव्यू मोड — अभी कोई बाहरी AI API जुड़ा नहीं है। नीचे दिए गए उत्तर केवल स्थानीय AgriSense जानकारी पर आधारित हैं।",
        "fallback": (
            "मैं अभी ऑफ़लाइन प्रीव्यू मोड में हूँ (कोई बाहरी AI API कनेक्ट नहीं है)। आप AI फसल सिफ़ारिश, "
            "स्मार्ट सिंचाई सलाह (ESP32 + DHT11), और किसान बाज़ार का उपयोग कर सकते हैं। खुले कृषि प्रश्नों "
            "के लिए app.py में AI API जोड़ें।"
        ),
        "crop": (
            "आपका Random Forest मॉडल (predict_crop.py) सक्रिय है! AI फसल सिफ़ारिश पेज पर N, P, K, "
            "मिट्टी का pH, तापमान, नमी और वर्षा दर्ज करके 22 फसलों में से उपयुक्त फसल जानें।"
        ),
        "irrigation": (
            "स्मार्ट सिंचाई irrigation.py के नियमों पर काम करती है: <=30% नमी = कम, 31–60% = मध्यम, >60% = अधिक। "
            "केवल असली ESP32 + DHT11 रीडिंग दिखाई जाती हैं। स्वचालित पंप नियंत्रण अभी लागू नहीं है।"
        ),
        "price": (
            "AgriSense में अब कर्नाटक की छह चुनी हुई फसलों के लिए ऐतिहासिक मंडी मूल्य अनुमान मॉडल उपलब्ध है। "
            "यह जनवरी 2024 से 20 अप्रैल 2026 तक के डेटा पर आधारित है। यह लाइव मंडी भाव या भविष्य का "
            "मूल्य पूर्वानुमान नहीं है; अनुमान निश्चित बिक्री मूल्य नहीं है।"
        ),
        "market": (
            "किसान बाज़ार SQLite डेटाबेस से जुड़ा है! गेस्ट उपलब्ध फसलें देख सकते हैं। फसल बेचने या विक्रेता "
            "से संपर्क करने के लिए लॉगिन करें।"
        ),
    },
    "te": {
        "banner": "ప్రివ్యూ మోడ్ — ప్రస్తుతం బాహ్య AI API కనెక్ట్ చేయబడలేదు. క్రింది సమాధానాలు స్థానిక AgriSense సమాచారం మాత్రమే.",
        "fallback": (
            "నేను ప్రస్తుతం ఆఫ్‌లైన్ ప్రివ్యూ మోడ్‌లో ఉన్నాను (బాహ్య AI API లేదు). మీరు AI పంట సూచన, "
            "స్మార్ట్ నీటిపారుదల సలహా (ESP32 + DHT11), మరియు రైతు మార్కెట్‌ను ఉపయోగించవచ్చు. "
            "పూర్తి AI సమాధానాల కోసం app.py లో AI API కనెక్ట్ చేయండి."
        ),
        "crop": (
            "మీ Random Forest మోడల్ (predict_crop.py) సిద్ధంగా ఉంది! AI పంట సూచన పేజీలో N, P, K, pH, "
            "ఉష్ణోగ్రత, తేమ మరియు వర్షపాతం విలువలను నమోదు చేసి 22 పంటల్లో సూచన పొందండి."
        ),
        "irrigation": (
            "స్మార్ట్ నీటిపారుదల irrigation.py నియమాలను ఉపయోగిస్తుంది: <=30% తక్కువ, 31–60% మధ్యస్థం, >60% ఎక్కువ. "
            "ఆటోమేటిక్ పంప్ నియంత్రణ ఇంకా అమలు కాలేదు."
        ),
        "price": (
            "AgriSense లో ఇప్పుడు కర్ణాటకలోని ఆరు ఎంపిక చేసిన పంటలకు చారిత్రక మార్కెట్ ధర అంచనా మోడల్ ఉంది. "
            "ఇది జనవరి 2024 నుండి ఏప్రిల్ 20, 2026 వరకు ఉన్న డేటాను ఉపయోగిస్తుంది. ఇది ప్రత్యక్ష మార్కెట్ ధర "
            "లేదా భవిష్యత్ ధర అంచనా కాదు; ఈ అంచనా ఖచ్చితమైన అమ్మకపు ధర కాదు."
        ),
        "market": (
            "రైతు మార్కెట్ SQLite డేటాబేస్‌తో పనిచేస్తుంది! పంటలు పోస్ట్ చేయడానికి మరియు విక్రేతలను "
            "సంప్రదించడానికి దయచేసి లాగిన్ చేయండి."
        ),
    },
    "ta": {
        "banner": "முன்னோட்ட நிலை — வெளிப்புற AI API இன்னும் இணைக்கப்படவில்லை. கீழே உள்ள பதில்கள் உள்ளூர் AgriSense தகவல் மட்டுமே.",
        "fallback": (
            "நான் தற்போது ஆஃப்லைன் முன்னோட்ட நிலையில் உள்ளேன் (AI API இணைக்கப்படவில்லை). AI பயிர் பரிந்துரை, "
            "ஸ்மார்ட் நீர்ப்பாசன ஆலோசனை (ESP32 + DHT11), மற்றும் விவசாயிகள் சந்தையை நீங்கள் பயன்படுத்தலாம். "
            "திறந்த கேள்விகளுக்கு app.py இல் AI API இணைக்கவும்."
        ),
        "crop": (
            "உங்கள் Random Forest மாதிரி (predict_crop.py) செயல்படுகிறது! AI பயிர் பரிந்துரை பக்கத்தில் "
            "N, P, K, மண் pH, வெப்பநிலை, ஈரப்பதம், மழை ஆகியவற்றை உள்ளிட்டு 22 பயிர்களில் பரிந்துரை பெறுங்கள்."
        ),
        "irrigation": (
            "ஸ்மார்ட் நீர்ப்பாசனம் irrigation.py விதிகளைப் பயன்படுத்துகிறது: <=30% குறைவு, 31–60% மிதமானது, >60% அதிகம். "
            "தானியங்கி பம்ப் கட்டுப்பாடு இன்னும் செயல்படுத்தப்படவில்லை."
        ),
        "price": (
            "AgriSense இப்போது கர்நாடகாவின் தேர்ந்தெடுக்கப்பட்ட ஆறு பயிர்களுக்கு வரலாற்று சந்தை விலை மதிப்பீட்டு "
            "மாதிரியைக் கொண்டுள்ளது. இது ஜனவரி 2024 முதல் ஏப்ரல் 20, 2026 வரையிலான தரவைப் பயன்படுத்துகிறது. "
            "இது நேரடி சந்தை விலையோ எதிர்கால விலை கணிப்போ அல்ல; மதிப்பீடு உறுதியான விற்பனை விலை அல்ல."
        ),
        "market": (
            "விவசாயிகள் சந்தை SQLite உடன் இணைந்துள்ளது! பயிர்களைப் பதிவிட மற்றும் விற்பனையாளர்களைத் "
            "தொடர்புகொள்ள உள்நுழையவும்."
        ),
    },
}


@app.route("/api/assistant/reply", methods=["POST"])
def api_assistant_reply():
    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip().lower()
    lang = str(data.get("language", "en")).strip().lower()

    if lang not in ASSISTANT_RESPONSES:
        lang = "en"

    pack = ASSISTANT_RESPONSES[lang]

    if any(k in message for k in (
        "crop", "recommend", "npk", "soil", "ph",
        "ಬೆಳೆ", "फसल", "పంట", "பயிர்"
    )):
        reply = pack["crop"]
        topic = "crop"

    elif any(k in message for k in (
        "water", "irrigat", "moisture", "esp32", "dht", "pump",
        "ನೀರಾ", "ತೇವ", "सिंचाई", "నీటి", "நீர்"
    )):
        reply = pack["irrigation"]
        topic = "irrigation"

    elif any(k in message for k in (
        "price", "market rate", "mandi", "ಬೆಲೆ",
        "कीमत", "भाव", "ధర", "விலை"
    )):
        reply = pack["price"]
        topic = "price"

    elif any(k in message for k in (
        "sell", "buy", "listing", "marketplace", "ಮಾರುಕಟ್ಟೆ",
        "बाज़ार", "మార్కెట్", "சந்தை"
    )):
        reply = pack["market"]
        topic = "marketplace"

    else:
        reply = pack["fallback"]
        topic = "general"

    return jsonify({
        "success": True,
        "api_connected": False,
        "language": lang,
        "topic": topic,
        "reply": reply,
        "notice": pack["banner"],
    })


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":
    print("\n===========================================")
    print("  AgriSense Web Platform Starting...")
    print("  Open: http://127.0.0.1:5000")
    print("===========================================\n")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
    )