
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

from google import genai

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
    raise RuntimeError(
        "Please set AGRISENSE_SECRET_KEY before starting AgriSense."
    )

app.secret_key = secret_key
database.init_db()


# ==========================================
# WEBSITE LANGUAGE SETTINGS
# ==========================================

SUPPORTED_LANGUAGES = {
    "en": "English",
    "kn": "ಕನ್ನಡ",
    "hi": "हिन्दी",
    "te": "తెలుగు",
    "ta": "தமிழ்",
}

DEFAULT_LANGUAGE = "en"


def _safe_local_path(value, fallback=None):
    """Allow only local application paths for redirects."""

    if not value:
        return fallback or url_for("dashboard")

    value = str(value).strip()

    if not value.startswith("/") or value.startswith("//"):
        return fallback or url_for("dashboard")

    return value


def get_current_user():
    user_id = session.get("user_id")

    if not user_id:
        return None

    return database.get_user_by_id(user_id)


def get_current_language(user=None):
    """Get the saved user language or temporary session language."""

    if user is None:
        user = get_current_user()

    if user:
        saved_language = user.get("preferred_language", "")

        if saved_language in SUPPORTED_LANGUAGES:
            return saved_language

    session_language = session.get("language", DEFAULT_LANGUAGE)

    if session_language in SUPPORTED_LANGUAGES:
        return session_language

    return DEFAULT_LANGUAGE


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
        "current_language": get_current_language(user),
        "language_options": SUPPORTED_LANGUAGES,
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
    next_url = _safe_local_path(
        request.args.get("next"),
        url_for("dashboard"),
    )

    if mode not in ("login", "register"):
        mode = "login"

    session["post_language_next"] = next_url

    return render_template(
        "auth.html",
        mode=mode,
        next_url=next_url,
    )


@app.route("/choose-language")
def choose_language():
    """Show language selection when a registered user has no preference."""

    user = get_current_user()

    if not user:
        return redirect(url_for("auth_page"))

    saved_language = user.get("preferred_language", "")

    if saved_language in SUPPORTED_LANGUAGES:
        next_url = _safe_local_path(
            session.pop("post_language_next", None)
        )
        return redirect(next_url)

    next_url = _safe_local_path(
        session.get("post_language_next"),
        url_for("dashboard"),
    )

    return render_template(
        "language.html",
        languages=SUPPORTED_LANGUAGES,
        next_url=next_url,
    )


@app.route("/set-language", methods=["POST"])
def set_language():
    """Save language for logged-in users or temporarily for guests."""

    language = str(
        request.form.get("language", "")
    ).strip().lower()

    if language not in SUPPORTED_LANGUAGES:
        return jsonify({
            "success": False,
            "error": "Please select a supported language.",
        }), 400

    user = get_current_user()

    if user:
        try:
            database.update_user_language(
                user["id"],
                language,
            )
        except Exception:
            app.logger.exception(
                "Could not save user language preference."
            )

            return jsonify({
                "success": False,
                "error": "Could not save your language preference.",
            }), 500

    session["language"] = language

    next_url = _safe_local_path(
        request.form.get("next") or session.pop(
            "post_language_next",
            None,
        ),
        url_for("dashboard"),
    )

    session.pop("post_language_next", None)

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({
            "success": True,
            "language": language,
            "redirect_url": next_url,
        })

    return redirect(next_url)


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
        return jsonify({
            "success": False,
            "error": error,
        }), 400

    session["user_id"] = user["id"]
    session["is_guest"] = False

    # New users must select their preferred website language.
    session.pop("language", None)

    return jsonify({
        "success": True,
        "user": user,
        "redirect_url": url_for("choose_language"),
    })


@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or request.form

    email = data.get("email", "")
    password = data.get("password", "")

    user = database.authenticate_user(email, password)

    if not user:
        return jsonify({
            "success": False,
            "error": "Invalid email or password.",
        }), 401

    session["user_id"] = user["id"]
    session["is_guest"] = False

    saved_language = user.get("preferred_language", "")

    if saved_language not in SUPPORTED_LANGUAGES:
        session.pop("language", None)

        return jsonify({
            "success": True,
            "user": user,
            "redirect_url": url_for("choose_language"),
        })

    session["language"] = saved_language

    next_url = _safe_local_path(
        session.pop("post_language_next", None),
        url_for("dashboard"),
    )

    return jsonify({
        "success": True,
        "user": user,
        "redirect_url": next_url,
    })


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
        "language": get_current_language(user),
    })


# ==========================================
# AI CROP RECOMMENDATION API
# ==========================================

@app.route("/api/dataset-summary")
def api_dataset_summary():
    return jsonify({
        "success": True,
        "data": get_dataset_summary(),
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
                "error": err,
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
        app.logger.exception("Crop prediction failed.")

        return jsonify({
            "success": False,
            "error": (
                "Prediction failed while running crop_model.pkl: "
                f"{exc}"
            ),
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
        "result": result,
    })


# ==========================================
# CROP PRICE ESTIMATION API
# ==========================================

@app.route("/api/price-options")
def api_price_options():
    try:
        return jsonify({
            "success": True,
            "data": get_price_options(),
        })

    except Exception:
        app.logger.exception(
            "Could not load price estimation options."
        )

        return jsonify({
            "success": False,
            "error": "Could not load crop price options.",
        }), 500


@app.route("/api/predict-price", methods=["POST"])
def api_predict_price():
    data = request.get_json(silent=True) or {}

    required_fields = ("crop", "state", "market", "date")

    for field in required_fields:
        if not str(data.get(field, "")).strip():
            return jsonify({
                "success": False,
                "error": f"Please provide {field}.",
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
            "error": (
                "Price estimation failed. "
                "Please check the server logs."
            ),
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
        "data": get_irrigation_metadata(),
    })


@app.route("/api/irrigation/ports")
def api_irrigation_ports():
    return jsonify({
        "success": True,
        "ports": list_serial_ports(),
    })


@app.route("/api/irrigation/read-esp32", methods=["POST"])
def api_read_esp32():
    data = request.get_json(silent=True) or {}

    port = str(data.get("port", "COM5")).strip() or "COM5"

    try:
        baudrate = int(data.get("baudrate", 115200))
        timeout = min(max(int(data.get("timeout", 15)), 5), 35)
        samples = min(max(int(data.get("samples", 5)), 1), 10)
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "error": "Invalid ESP32 connection settings.",
        }), 400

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
            "error": "Unauthorized sensor upload.",
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "A JSON reading is required.",
        }), 400

    moisture, error = _parse_float(
        data,
        "moisture",
        minimum=0,
        maximum=100,
    )

    if error:
        return jsonify({
            "success": False,
            "error": error,
        }), 400

    temperature, error = _parse_float(
        data,
        "temperature",
        minimum=-10,
        maximum=60,
    )

    if error:
        return jsonify({
            "success": False,
            "error": error,
        }), 400

    humidity, error = _parse_float(
        data,
        "humidity",
        minimum=0,
        maximum=100,
    )

    if error:
        return jsonify({
            "success": False,
            "error": error,
        }), 400

    raw_value = data.get("raw_value")

    if raw_value not in (None, ""):
        try:
            raw_value = int(raw_value)

            if raw_value < 0 or raw_value > 65535:
                raise ValueError

        except (ValueError, TypeError):
            return jsonify({
                "success": False,
                "error": "Invalid raw sensor value.",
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
        app.logger.exception(
            "Failed to save incoming ESP32 reading."
        )

        return jsonify({
            "success": False,
            "error": (
                "Could not save sensor reading to the database."
            ),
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
        app.logger.exception(
            "Could not retrieve latest sensor reading."
        )

        return jsonify({
            "success": False,
            "error": "Could not retrieve the latest sensor reading.",
        }), 500


@app.route("/api/irrigation/analyze", methods=["POST"])
def api_irrigation_analyze():
    data = request.get_json(silent=True) or {}

    crop = data.get("crop", "")
    soil_type = data.get("soil_type", "")
    growth_stage = data.get("growth_stage", "")

    moisture, err = _parse_float(
        data,
        "moisture",
        minimum=0,
        maximum=100,
    )

    if err:
        return jsonify({
            "success": False,
            "error": err,
        }), 400

    rainfall, err = _parse_float(
        data,
        "rainfall",
        minimum=0,
        maximum=1000,
    )

    if err:
        return jsonify({
            "success": False,
            "error": err,
        }), 400

    temperature, err = _parse_float(
        data,
        "temperature",
        minimum=-10,
        maximum=60,
        required=False,
    )

    if err:
        return jsonify({
            "success": False,
            "error": err,
        }), 400

    humidity, err = _parse_float(
        data,
        "humidity",
        minimum=0,
        maximum=100,
        required=False,
    )

    if err:
        return jsonify({
            "success": False,
            "error": err,
        }), 400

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
        return jsonify({
            "success": False,
            "error": error,
        }), 400

    database.log_irrigation_check(
        session.get("user_id"),
        result,
    )

    return jsonify({
        "success": True,
        "result": result,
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
        "listings": listings,
    })


@app.route("/api/marketplace/listings", methods=["POST"])
@login_required_api
def api_create_listing():
    data = request.get_json(silent=True) or {}

    crop_name = str(data.get("crop_name", "")).strip()
    location = str(data.get("location", "")).strip()
    category = str(
        data.get("category", "Grains & Cereals")
    ).strip()
    unit = str(data.get("unit", "quintal")).strip()
    price_unit = str(
        data.get("price_unit", f"per {unit}")
    ).strip()

    if not crop_name or not location:
        return jsonify({
            "success": False,
            "error": "Crop name and location are required.",
        }), 400

    quantity, err = _parse_float(
        data,
        "quantity",
        minimum=0.1,
    )

    if err:
        return jsonify({
            "success": False,
            "error": err,
        }), 400

    expected_price, err = _parse_float(
        data,
        "expected_price",
        minimum=1,
    )

    if err:
        return jsonify({
            "success": False,
            "error": err,
        }), 400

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
            "harvest_date": str(
                data.get("harvest_date", "")
            ).strip(),
            "quality_grade": str(
                data.get("quality_grade", "Standard")
            ).strip(),
            "description": str(
                data.get("description", "")
            ).strip()[:600],
            "contact_phone": str(
                data.get("contact_phone", "")
            ).strip()[:30],
        },
    )

    return jsonify({
        "success": True,
        "id": listing_id,
    }), 201


@app.route(
    "/api/marketplace/listings/<int:listing_id>/status",
    methods=["PATCH"],
)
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
            "error": "Listing not found or unauthorized.",
        }), 404

    return jsonify({"success": True})


@app.route(
    "/api/marketplace/listings/<int:listing_id>",
    methods=["DELETE"],
)
@login_required_api
def api_delete_listing(listing_id):
    deleted = database.delete_listing(
        listing_id,
        session["user_id"],
    )

    if not deleted:
        return jsonify({
            "success": False,
            "error": "Listing not found or unauthorized.",
        }), 404

    return jsonify({"success": True})


@app.route(
    "/api/marketplace/listings/<int:listing_id>/inquire",
    methods=["POST"],
)
@login_required_api
def api_create_inquiry(listing_id):
    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip()

    if len(message) < 5:
        return jsonify({
            "success": False,
            "error": (
                "Please enter a short message "
                "(at least 5 characters)."
            ),
        }), 400

    offered_price, err = _parse_float(
        data,
        "offered_price",
        minimum=1,
        required=False,
    )

    if err:
        return jsonify({
            "success": False,
            "error": err,
        }), 400

    inquiry_id, error = database.create_inquiry(
        listing_id=listing_id,
        buyer_id=session["user_id"],
        message=message,
        offered_price=offered_price,
        buyer_phone=str(
            data.get("buyer_phone", "")
        ).strip()[:30],
    )

    if error:
        return jsonify({
            "success": False,
            "error": error,
        }), 400

    return jsonify({
        "success": True,
        "id": inquiry_id,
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
# MULTILINGUAL AI FARMER ASSISTANT
# ==========================================

ASSISTANT_RESPONSES = {
    "en": {
        "banner": (
            "Gemini AI is temporarily unavailable. "
            "Showing local AgriSense guidance."
        ),
        "fallback": (
            "I can help with farming questions about crops, soil, irrigation, "
            "fertilizers, pests, diseases and AgriSense features. Please try again."
        ),
        "crop": (
            "Open AI Crop Recommendation and enter your soil N, P, K, pH, "
            "temperature, humidity and rainfall values to get a crop suggestion."
        ),
        "irrigation": (
            "AgriSense uses soil moisture readings and irrigation advisory rules. "
            "Live readings must come from the ESP32 and DHT11 or be clearly "
            "labelled manual inputs."
        ),
        "price": (
            "AgriSense provides experimental historical mandi-price estimates "
            "for selected crops. These are not live prices or guaranteed selling prices."
        ),
        "market": (
            "Guests can browse available crops in the Farmer Marketplace. "
            "Login is required to post a crop or contact a seller."
        ),
    },

    "kn": {
        "banner": (
            "Gemini AI ರೈತ ಸಹಾಯಕ ತಾತ್ಕಾಲಿಕವಾಗಿ ಲಭ್ಯವಿಲ್ಲ. "
            "ಸ್ಥಳೀಯ AgriSense ಮಾಹಿತಿ ತೋರಿಸಲಾಗುತ್ತಿದೆ."
        ),
        "fallback": (
            "ಬೆಳೆ, ಮಣ್ಣು, ನೀರಾವರಿ, ಗೊಬ್ಬರ, ಕೀಟ ಮತ್ತು ರೋಗಗಳ ಬಗ್ಗೆ "
            "ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಕೇಳಿ."
        ),
        "crop": (
            "AI ಬೆಳೆ ಶಿಫಾರಸು ಪುಟದಲ್ಲಿ N, P, K, pH, ತಾಪಮಾನ, "
            "ತೇವಾಂಶ ಮತ್ತು ಮಳೆಯ ಮಾಹಿತಿಯನ್ನು ನಮೂದಿಸಿ."
        ),
        "irrigation": (
            "AgriSense ಮಣ್ಣಿನ ತೇವಾಂಶ ಮತ್ತು ನೀರಾವರಿ ನಿಯಮಗಳನ್ನು ಬಳಸುತ್ತದೆ. "
            "ನೈಜ ಓದುವಿಕೆಗಳನ್ನು ESP32 ಮತ್ತು DHT11 ನಿಂದ ಪಡೆಯಲಾಗುತ್ತದೆ."
        ),
        "price": (
            "AgriSense ಆಯ್ದ ಬೆಳೆಗಳಿಗೆ ಐತಿಹಾಸಿಕ ಮಂಡಿ ಬೆಲೆ ಅಂದಾಜು ನೀಡುತ್ತದೆ. "
            "ಇದು ನೇರ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಅಲ್ಲ."
        ),
        "market": (
            "ಅತಿಥಿಗಳು ಮಾರುಕಟ್ಟೆಯಲ್ಲಿನ ಬೆಳೆಗಳನ್ನು ವೀಕ್ಷಿಸಬಹುದು. "
            "ಬೆಳೆ ಪೋಸ್ಟ್ ಮಾಡಲು ಅಥವಾ ಮಾರಾಟಗಾರರನ್ನು ಸಂಪರ್ಕಿಸಲು ಲಾಗಿನ್ ಅಗತ್ಯವಿದೆ."
        ),
    },

    "hi": {
        "banner": (
            "Gemini AI किसान सहायक अस्थायी रूप से उपलब्ध नहीं है। "
            "स्थानीय AgriSense जानकारी दिखाई जा रही है।"
        ),
        "fallback": (
            "फसल, मिट्टी, सिंचाई, खाद, कीट और रोगों के बारे में अपना सवाल पूछें।"
        ),
        "crop": (
            "AI फसल सिफारिश पेज पर N, P, K, pH, तापमान, "
            "नमी और वर्षा की जानकारी दर्ज करें।"
        ),
        "irrigation": (
            "AgriSense मिट्टी की नमी और सिंचाई नियमों का उपयोग करता है। "
            "वास्तविक रीडिंग ESP32 और DHT11 से मिलती हैं।"
        ),
        "price": (
            "AgriSense चुनी हुई फसलों के ऐतिहासिक मंडी भाव का अनुमान देता है। "
            "यह लाइव बाजार भाव नहीं है।"
        ),
        "market": (
            "मेहमान उपलब्ध फसलें देख सकते हैं। फसल पोस्ट करने या विक्रेता से "
            "संपर्क करने के लिए लॉगिन आवश्यक है।"
        ),
    },

    "te": {
        "banner": (
            "Gemini AI రైతు సహాయకుడు తాత్కాలికంగా అందుబాటులో లేదు. "
            "స్థానిక AgriSense సమాచారం చూపబడుతోంది."
        ),
        "fallback": (
            "పంటలు, నేల, నీటిపారుదల, ఎరువులు, పురుగులు మరియు "
            "వ్యాధుల గురించి ప్రశ్న అడగండి."
        ),
        "crop": (
            "AI పంట సూచన పేజీలో N, P, K, pH, ఉష్ణోగ్రత, "
            "తేమ మరియు వర్షపాతం వివరాలను నమోదు చేయండి."
        ),
        "irrigation": (
            "AgriSense నేల తేమ మరియు నీటిపారుదల నియమాలను ఉపయోగిస్తుంది. "
            "నిజమైన రీడింగ్‌లు ESP32 మరియు DHT11 నుండి వస్తాయి."
        ),
        "price": (
            "AgriSense ఎంపిక చేసిన పంటలకు చారిత్రక మార్కెట్ ధర అంచనాలను అందిస్తుంది. "
            "ఇవి ప్రత్యక్ష మార్కెట్ ధరలు కావు."
        ),
        "market": (
            "అతిథులు అందుబాటులో ఉన్న పంటలను చూడవచ్చు. పంటను పోస్ట్ చేయడానికి "
            "లేదా విక్రేతను సంప్రదించడానికి లాగిన్ అవసరం."
        ),
    },

    "ta": {
        "banner": (
            "Gemini AI விவசாயி உதவியாளர் தற்காலிகமாக கிடைக்கவில்லை. "
            "உள்ளூர் AgriSense தகவல் காட்டப்படுகிறது."
        ),
        "fallback": (
            "பயிர்கள், மண், நீர்ப்பாசனம், உரங்கள், பூச்சிகள் "
            "மற்றும் நோய்கள் பற்றி கேளுங்கள்."
        ),
        "crop": (
            "AI பயிர் பரிந்துரை பக்கத்தில் N, P, K, pH, வெப்பநிலை, "
            "ஈரப்பதம் மற்றும் மழை விவரங்களை உள்ளிடவும்."
        ),
        "irrigation": (
            "AgriSense மண் ஈரப்பதம் மற்றும் நீர்ப்பாசன விதிகளைப் பயன்படுத்துகிறது. "
            "உண்மையான அளவீடுகள் ESP32 மற்றும் DHT11 மூலம் பெறப்படுகின்றன."
        ),
        "price": (
            "AgriSense தேர்ந்தெடுக்கப்பட்ட பயிர்களுக்கு வரலாற்று சந்தை "
            "விலை மதிப்பீடுகளை வழங்குகிறது. இவை நேரடி சந்தை விலைகள் அல்ல."
        ),
        "market": (
            "விருந்தினர்கள் கிடைக்கும் பயிர்களைப் பார்க்கலாம். பயிரைப் பதிவு செய்ய "
            "அல்லது விற்பனையாளரைத் தொடர்புகொள்ள உள்நுழைய வேண்டும்."
        ),
    },
}


ASSISTANT_LANGUAGE_NAMES = {
    "en": "English",
    "kn": "Kannada",
    "hi": "Hindi",
    "te": "Telugu",
    "ta": "Tamil",
}


def detect_assistant_topic(message):
    """Identify the broad topic for response metadata."""

    text = message.lower()

    if any(word in text for word in (
        "crop", "seed", "variety", "recommend",
        "ಬೆಳೆ", "फसल", "పంట", "பயிர்"
    )):
        return "crop"

    if any(word in text for word in (
        "water", "irrigation", "moisture", "esp32", "dht",
        "pump", "ನೀರಾ", "ತೇವ", "सिंचाई", "నీటి", "நீர்"
    )):
        return "irrigation"

    if any(word in text for word in (
        "price", "mandi", "market rate", "ಬೆಲೆ",
        "कीमत", "भाव", "ధర", "விலை"
    )):
        return "price"

    if any(word in text for word in (
        "sell", "buy", "listing", "marketplace", "ಮಾರುಕಟ್ಟೆ",
        "बाज़ार", "మార్కెట్", "சந்தை"
    )):
        return "marketplace"

    return "general"


# ==========================================
# GEMINI AI WITH AUTOMATIC MODEL FALLBACK
# ==========================================

def generate_gemini_reply(message, language):
    """Generate farmer-friendly multilingual advice using Google Gemini."""

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if not api_key:
        app.logger.warning("GEMINI_API_KEY is missing.")
        return None

    language_rules = {
        "en": """
Write entirely in natural English.
Use simple English that Indian farmers can understand.
""",
        "kn": """
STRICT KANNADA LANGUAGE REQUIREMENT:

Write the complete answer in natural, grammatically correct Kannada.

1. Use ಕನ್ನಡ ಲಿಪಿ (Kannada script) for Kannada sentences.
2. NEVER use Devanagari script or Hindi words.
3. Do not mix Hindi and Kannada.
4. Do not write Kannada sentences using English letters.
5. Use simple Kannada that ordinary Karnataka farmers understand.
6. Use familiar agricultural terms:
   ನೆಲಗಡಲೆ, ಶೇಂಗಾ, ಮಣ್ಣು, ತೇವಾಂಶ, ನೀರಾವರಿ,
   ಗೊಬ್ಬರ, ಕೀಟಬಾಧೆ, ರೋಗ, ಹೂವು, ಕಾಯಿ.
7. Keep technical abbreviations such as ESP32, NPK and pH
   in their original form when necessary.
8. English technical terms may be explained in Kannada.
9. Start and finish the answer in Kannada.
10. Do not use Hindi greetings such as नमस्कार.
""",
        "hi": """
Write entirely in natural Hindi using Devanagari script.
Do not mix Kannada, Telugu or Tamil.
Use simple language suitable for Indian farmers.
""",
        "te": """
Write entirely in natural Telugu using Telugu script.
Do not mix Kannada, Hindi or Tamil.
Use simple language suitable for Andhra Pradesh and Telangana farmers.
""",
        "ta": """
Write entirely in natural Tamil using Tamil script.
Do not mix Kannada, Hindi or Telugu.
Use simple language suitable for Tamil-speaking farmers.
""",
    }

    language_name = ASSISTANT_LANGUAGE_NAMES.get(language, "English")
    selected_rules = language_rules.get(language, language_rules["en"])

    primary_model = os.environ.get(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite",
    ).strip() or "gemini-3.5-flash-lite"

    model_candidates = list(dict.fromkeys([
        primary_model,
        "gemini-3.5-flash-lite",
    ]))

    system_context = f"""
You are AgriSense AI Farmer Assistant.

You help Indian farmers with practical agricultural guidance.

MANDATORY RESPONSE LANGUAGE:
{selected_rules}

The selected response language is {language_name}.
Follow the language requirement even if the farmer uses another language.

AGRISENSE PROJECT FACTS:

1. Crop recommendation uses a Random Forest model.
   Inputs include N, P, K, temperature, humidity, pH and rainfall.

2. AgriSense does NOT have a physical NPK sensor.
   Exact NPK values come from agriculture department laboratory
   soil-test reports when available.
   Never describe laboratory readings as ESP32 sensor readings.

3. Soil moisture can be measured using the ESP32 soil moisture sensor.

4. Temperature and humidity can be measured using the DHT11 sensor.

5. Never invent sensor readings or laboratory results.

6. Irrigation advice is advisory.
   Automatic water-pump control is not implemented.

7. Crop price estimation uses historical Karnataka mandi data
   from January 2024 through April 20, 2026.
   It is not a live mandi price service or guaranteed future forecast.

8. Guests can browse marketplace listings.
   Login is required to post crops or contact sellers.

AGRICULTURAL ANSWER RULES:

- Give practical steps in a clear order.
- Ask for crop name, location, soil type and growth stage
  when additional information is needed.
- Do not invent fertilizer quantities or pesticide doses.
- Recommend soil testing before specific nutrient recommendations.
- Explain that pest identification should happen before spraying.
- Never recommend unsafe chemical mixing.
- Follow registered product labels and local agricultural advice.
- For serious crop problems, recommend consulting a qualified
  agricultural officer or agronomist.
- Clearly state uncertainty when the cause is not known.
- Keep answers concise but useful.
- Do not pretend to have inspected the farmer's field.

FORMAT:
Use short paragraphs and numbered steps where useful.
Avoid unnecessary English headings when the selected language
is Kannada, Hindi, Telugu or Tamil.
"""

    prompt = f"""
{system_context}

FARMER'S QUESTION:
{message}

IMPORTANT FINAL INSTRUCTION:
Answer the farmer directly in {language_name}.
Follow the selected language's script and grammar throughout.
Do not begin with a greeting in another language.
"""

    try:
        client = genai.Client(api_key=api_key)
    except Exception:
        app.logger.exception("Could not initialize Gemini client.")
        return None

    for model_name in model_candidates:
        try:
            app.logger.info("Trying Gemini model: %s", model_name)

            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config={
                    "temperature": 0.2,
                },
            )

            reply = getattr(response, "text", None)

            if reply and reply.strip():
                app.logger.info(
                    "Gemini generated a %s response using %s.",
                    language_name,
                    model_name,
                )
                return reply.strip()

            app.logger.warning(
                "Gemini returned an empty response: %s",
                model_name,
            )

        except Exception:
            app.logger.exception(
                "Gemini model failed: %s",
                model_name,
            )

    app.logger.error("All Gemini model attempts failed.")
    return None


# ==========================================
# AI FARMER ASSISTANT API
# ==========================================

@app.route("/api/assistant/reply", methods=["POST"])
def api_assistant_reply():
    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip()
    lang = str(data.get("language", "en")).strip().lower()

    if lang not in ASSISTANT_RESPONSES:
        lang = "en"

    if not message:
        return jsonify({
            "success": False,
            "error": "Please enter a farming question.",
        }), 400

    if len(message) > 2000:
        return jsonify({
            "success": False,
            "error": (
                "Please keep your question below 2000 characters."
            ),
        }), 400

    pack = ASSISTANT_RESPONSES[lang]
    topic = detect_assistant_topic(message)

    reply = generate_gemini_reply(message, lang)

    if reply:
        return jsonify({
            "success": True,
            "api_connected": True,
            "provider": "Google Gemini",
            "language": lang,
            "topic": topic,
            "reply": reply,
            "notice": "Powered by Google Gemini AI.",
        })

    # Local fallback if Gemini is unavailable.
    if topic == "crop":
        fallback_reply = pack["crop"]

    elif topic == "irrigation":
        fallback_reply = pack["irrigation"]

    elif topic == "price":
        fallback_reply = pack["price"]

    elif topic == "marketplace":
        fallback_reply = pack["market"]

    else:
        fallback_reply = pack["fallback"]

    return jsonify({
        "success": True,
        "api_connected": False,
        "provider": "Local AgriSense fallback",
        "language": lang,
        "topic": topic,
        "reply": fallback_reply,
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
