"""
AgriSense SQLite Database Helper
--------------------------------
Handles users, marketplace listings, buyer inquiries, prediction logs,
and irrigation advisory logs. Uses simple, beginner-friendly SQLite queries.
"""

import os
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "agrisense.db")


def get_connection():
    """Return a SQLite connection with dictionary-like row access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they do not already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # Users table (farmers / buyers)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'farmer',
            phone TEXT DEFAULT '',
            location TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Farmer Marketplace listings
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            crop_name TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'Grains & Cereals',
            quantity REAL NOT NULL,
            unit TEXT NOT NULL DEFAULT 'quintal',
            expected_price REAL NOT NULL,
            price_unit TEXT NOT NULL DEFAULT 'per quintal',
            location TEXT NOT NULL,
            harvest_date TEXT DEFAULT '',
            quality_grade TEXT DEFAULT 'Standard',
            description TEXT DEFAULT '',
            contact_phone TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'available',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    """)

    # Buyer inquiries on marketplace listings
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL,
            buyer_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            offered_price REAL,
            buyer_phone TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (listing_id) REFERENCES listings (id) ON DELETE CASCADE,
            FOREIGN KEY (buyer_id) REFERENCES users (id) ON DELETE CASCADE
        )
    """)

    # History of real AI crop recommendations made via the web app
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crop_predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            nitrogen REAL NOT NULL,
            phosphorus REAL NOT NULL,
            potassium REAL NOT NULL,
            temperature REAL NOT NULL,
            humidity REAL NOT NULL,
            ph REAL NOT NULL,
            rainfall REAL NOT NULL,
            recommended_crop TEXT NOT NULL,
            confidence REAL,
            input_note TEXT DEFAULT 'Manual / Lab input',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
        )
    """)

    # History of smart irrigation advisory checks
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS irrigation_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            crop TEXT NOT NULL,
            soil_type TEXT NOT NULL,
            growth_stage TEXT NOT NULL,
            moisture REAL NOT NULL,
            moisture_source TEXT NOT NULL,
            temperature REAL,
            temperature_source TEXT,
            humidity REAL,
            humidity_source TEXT,
            rainfall REAL NOT NULL,
            raw_sensor_value INTEGER,
            condition_label TEXT NOT NULL,
            advisory TEXT NOT NULL,
            is_critical_stage INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
        )
    """)

    # Store real ESP32 serial readings whenever captured
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            port TEXT NOT NULL,
            moisture REAL,
            raw_value INTEGER,
            temperature REAL,
            humidity REAL,
            moisture_samples INTEGER DEFAULT 0,
            temp_samples INTEGER DEFAULT 0,
            humidity_samples INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# ---------- User helpers ----------

def create_user(full_name, email, password, role="farmer", phone="", location=""):
    """Create a new user account. Returns (user_dict, error_message)."""
    clean_email = email.strip().lower()
    if not full_name.strip() or not clean_email or len(password) < 6:
        return None, "Please enter your name, a valid email, and a password of at least 6 characters."

    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO users (full_name, email, password_hash, role, phone, location)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                full_name.strip(),
                clean_email,
                generate_password_hash(password),
                role if role in ("farmer", "buyer") else "farmer",
                phone.strip(),
                location.strip(),
            ),
        )
        conn.commit()
        user = conn.execute(
            "SELECT id, full_name, email, role, phone, location, created_at FROM users WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()
        return dict(user), None
    except sqlite3.IntegrityError:
        return None, "An account with this email already exists."
    finally:
        conn.close()


def authenticate_user(email, password):
    """Verify email and password. Returns user dict without hash or None."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE email = ?",
        (email.strip().lower(),),
    ).fetchone()
    conn.close()

    if row and check_password_hash(row["password_hash"], password):
        user = dict(row)
        user.pop("password_hash", None)
        return user
    return None


def get_user_by_id(user_id):
    if not user_id:
        return None
    conn = get_connection()
    row = conn.execute(
        "SELECT id, full_name, email, role, phone, location, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------- Marketplace helpers ----------

def create_listing(user_id, data):
    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO listings (
            user_id, crop_name, category, quantity, unit,
            expected_price, price_unit, location, harvest_date,
            quality_grade, description, contact_phone
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            data["crop_name"],
            data["category"],
            data["quantity"],
            data["unit"],
            data["expected_price"],
            data["price_unit"],
            data["location"],
            data.get("harvest_date", ""),
            data.get("quality_grade", "Standard"),
            data.get("description", ""),
            data.get("contact_phone", ""),
        ),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def get_listings(search="", category="", status="available", include_contact=False):
    conn = get_connection()
    clauses = []
    params = []

    if status and status != "all":
        clauses.append("l.status = ?")
        params.append(status)

    if category and category != "all":
        clauses.append("l.category = ?")
        params.append(category)

    if search:
        like = f"%{search.strip()}%"
        clauses.append("(l.crop_name LIKE ? OR l.location LIKE ? OR l.description LIKE ?)")
        params.extend([like, like, like])

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = conn.execute(
        f"""
        SELECT l.*, u.full_name AS seller_name, u.location AS seller_location,
               u.phone AS seller_phone, u.email AS seller_email,
               (SELECT COUNT(*) FROM inquiries i WHERE i.listing_id = l.id) AS inquiry_count
        FROM listings l
        JOIN users u ON l.user_id = u.id
        {where_sql}
        ORDER BY l.created_at DESC
        """,
        params,
    ).fetchall()
    conn.close()

    results = []
    for row in rows:
        item = dict(row)
        # Only reveal seller contact info to logged-in users
        if not include_contact:
            item["contact_phone"] = None
            item["seller_phone"] = None
            item["seller_email"] = None
        results.append(item)
    return results


def update_listing_status(listing_id, user_id, status):
    if status not in ("available", "sold"):
        return False
    conn = get_connection()
    cur = conn.execute(
        "UPDATE listings SET status = ? WHERE id = ? AND user_id = ?",
        (status, listing_id, user_id),
    )
    conn.commit()
    changed = cur.rowcount > 0
    conn.close()
    return changed


def delete_listing(listing_id, user_id):
    conn = get_connection()
    cur = conn.execute(
        "DELETE FROM listings WHERE id = ? AND user_id = ?",
        (listing_id, user_id),
    )
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted


def create_inquiry(listing_id, buyer_id, message, offered_price=None, buyer_phone=""):
    conn = get_connection()
    listing = conn.execute(
        "SELECT id, user_id FROM listings WHERE id = ?",
        (listing_id,),
    ).fetchone()
    if not listing:
        conn.close()
        return None, "Listing not found."
    if listing["user_id"] == buyer_id:
        conn.close()
        return None, "You cannot send a buyer inquiry on your own listing."

    cur = conn.execute(
        """
        INSERT INTO inquiries (listing_id, buyer_id, message, offered_price, buyer_phone)
        VALUES (?, ?, ?, ?, ?)
        """,
        (listing_id, buyer_id, message.strip(), offered_price, buyer_phone.strip()),
    )
    conn.commit()
    inquiry_id = cur.lastrowid
    conn.close()
    return inquiry_id, None


def get_inquiries_for_user(user_id):
    """Return inquiries received on the user's listings and sent by the user."""
    conn = get_connection()
    received = conn.execute(
        """
        SELECT i.*, l.crop_name, l.unit, l.expected_price, u.full_name AS buyer_name, u.email AS buyer_email
        FROM inquiries i
        JOIN listings l ON i.listing_id = l.id
        JOIN users u ON i.buyer_id = u.id
        WHERE l.user_id = ?
        ORDER BY i.created_at DESC
        """,
        (user_id,),
    ).fetchall()

    sent = conn.execute(
        """
        SELECT i.*, l.crop_name, l.unit, l.expected_price, l.location, u.full_name AS seller_name
        FROM inquiries i
        JOIN listings l ON i.listing_id = l.id
        JOIN users u ON l.user_id = u.id
        WHERE i.buyer_id = ?
        ORDER BY i.created_at DESC
        """,
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in received], [dict(s) for s in sent]


# ---------- Logging & dashboard stats ----------

def log_prediction(user_id, payload, recommended_crop, confidence, input_note="Manual / Lab input"):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO crop_predictions (
            user_id, nitrogen, phosphorus, potassium, temperature,
            humidity, ph, rainfall, recommended_crop, confidence, input_note
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            payload["N"],
            payload["P"],
            payload["K"],
            payload["temperature"],
            payload["humidity"],
            payload["ph"],
            payload["rainfall"],
            recommended_crop,
            confidence,
            input_note,
        ),
    )
    conn.commit()
    conn.close()


def get_recent_predictions(limit=6):
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT id, nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall,
               recommended_crop, confidence, input_note, created_at
        FROM crop_predictions
        ORDER BY created_at DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def log_irrigation_check(user_id, result):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO irrigation_logs (
            user_id, crop, soil_type, growth_stage, moisture, moisture_source,
            temperature, temperature_source, humidity, humidity_source,
            rainfall, raw_sensor_value, condition_label, advisory, is_critical_stage
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            result["crop"],
            result["soil_type"],
            result["growth_stage"],
            result["moisture"],
            result["moisture_source"],
            result.get("temperature"),
            result.get("temperature_source"),
            result.get("humidity"),
            result.get("humidity_source"),
            result["rainfall"],
            result.get("raw_sensor_value"),
            result["condition_label"],
            result["recommendation_summary"],
            1 if result["is_critical_stage"] else 0,
        ),
    )
    conn.commit()
    conn.close()


def log_sensor_reading(reading):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO sensor_readings (
            port, moisture, raw_value, temperature, humidity,
            moisture_samples, temp_samples, humidity_samples
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            reading.get("port", "COM5"),
            reading.get("moisture"),
            reading.get("raw_value"),
            reading.get("temperature"),
            reading.get("humidity"),
            reading.get("moisture_samples", 0),
            reading.get("temp_samples", 0),
            reading.get("humidity_samples", 0),
        ),
    )
    conn.commit()
    conn.close()


def get_latest_sensor_reading():
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM sensor_readings ORDER BY created_at DESC LIMIT 1"
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_recent_irrigation_logs(limit=6):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM irrigation_logs ORDER BY created_at DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_dashboard_counts():
    conn = get_connection()
    counts = {
        "predictions": conn.execute("SELECT COUNT(*) FROM crop_predictions").fetchone()[0],
        "irrigation_checks": conn.execute("SELECT COUNT(*) FROM irrigation_logs").fetchone()[0],
        "active_listings": conn.execute("SELECT COUNT(*) FROM listings WHERE status = 'available'").fetchone()[0],
        "total_listings": conn.execute("SELECT COUNT(*) FROM listings").fetchone()[0],
        "users": conn.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        "sensor_captures": conn.execute("SELECT COUNT(*) FROM sensor_readings").fetchone()[0],
    }
    conn.close()
    return counts
