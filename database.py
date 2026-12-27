"""
AgriSense Database Helper
-------------------------
Local development: SQLite (agrisense.db)
Cloud deployment: Neon PostgreSQL (DATABASE_URL)

Supports users, marketplace listings, buyer inquiries,
crop predictions, irrigation logs and ESP32 sensor readings.
"""

import os
import sqlite3

from werkzeug.security import generate_password_hash, check_password_hash


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "agrisense.db")
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()

SUPPORTED_LANGUAGES = ("en", "kn", "hi", "te", "ta")


def using_postgres():
    return bool(DATABASE_URL)


def get_connection():
    """Return a SQLite or PostgreSQL connection."""

    if using_postgres():
        import psycopg
        from psycopg.rows import dict_row

        url = DATABASE_URL

        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)

        return psycopg.connect(
            url,
            row_factory=dict_row,
            connect_timeout=20
        )

    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def execute(conn, query, params=()):
    """Execute SQL with the correct placeholder style."""

    if using_postgres():
        query = query.replace("?", "%s")

    return conn.execute(query, params)


def insert_and_get_id(conn, query, params=()):
    """Insert a record and safely return its generated ID."""

    if using_postgres():
        cursor = execute(
            conn,
            query + " RETURNING id",
            params
        )
        return cursor.fetchone()["id"]

    cursor = execute(conn, query, params)
    return cursor.lastrowid


# ---------- Database initialization ----------

TABLES = [
    """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'farmer',
        phone TEXT DEFAULT '',
        location TEXT DEFAULT '',
        preferred_language TEXT NOT NULL DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,

    """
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
    """,

    """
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
    """,

    """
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
    """,

    """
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
    """,

    """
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
    """
]


def _ensure_preferred_language_column(conn):
    """
    Safely add preferred_language to databases created by older
    AgriSense versions. Existing users receive an empty preference
    and will be asked to choose a language at their next login.
    """

    if using_postgres():
        row = execute(
            conn,
            """
            SELECT 1
            FROM information_schema.columns
            WHERE table_schema = current_schema()
              AND table_name = 'users'
              AND column_name = 'preferred_language'
            """
        ).fetchone()

        if not row:
            conn.execute(
                """
                ALTER TABLE users
                ADD COLUMN preferred_language TEXT NOT NULL DEFAULT ''
                """
            )

    else:
        columns = conn.execute(
            "PRAGMA table_info(users)"
        ).fetchall()

        column_names = {row["name"] for row in columns}

        if "preferred_language" not in column_names:
            conn.execute(
                """
                ALTER TABLE users
                ADD COLUMN preferred_language TEXT NOT NULL DEFAULT ''
                """
            )


def init_db():
    """Create all required database tables and apply safe migrations."""

    conn = get_connection()

    try:
        for statement in TABLES:

            if using_postgres():
                statement = statement.replace(
                    "INTEGER PRIMARY KEY AUTOINCREMENT",
                    "BIGSERIAL PRIMARY KEY"
                )

                statement = statement.replace(
                    "INTEGER",
                    "BIGINT"
                )

                statement = statement.replace(
                    "REAL",
                    "DOUBLE PRECISION"
                )

            conn.execute(statement)

        _ensure_preferred_language_column(conn)
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ---------- User helpers ----------

def create_user(full_name, email, password, role="farmer",
                phone="", location=""):

    clean_email = email.strip().lower()

    if not full_name.strip() or not clean_email or len(password) < 6:
        return None, (
            "Please enter your name, a valid email, "
            "and a password of at least 6 characters."
        )

    conn = get_connection()

    try:
        new_id = insert_and_get_id(
            conn,
            """
            INSERT INTO users (
                full_name, email, password_hash, role, phone,
                location, preferred_language
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                full_name.strip(),
                clean_email,
                generate_password_hash(password),
                role if role in ("farmer", "buyer") else "farmer",
                phone.strip(),
                location.strip(),
                ""
            )
        )

        conn.commit()

        user = execute(
            conn,
            """
            SELECT id, full_name, email, role, phone, location,
                   preferred_language, created_at
            FROM users WHERE id = ?
            """,
            (new_id,)
        ).fetchone()

        return dict(user), None

    except Exception as exc:
        conn.rollback()

        if (
            isinstance(exc, sqlite3.IntegrityError)
            or getattr(exc, "sqlstate", None) == "23505"
        ):
            return None, "An account with this email already exists."

        raise

    finally:
        conn.close()


def authenticate_user(email, password):
    conn = get_connection()

    try:
        row = execute(
            conn,
            "SELECT * FROM users WHERE email = ?",
            (email.strip().lower(),)
        ).fetchone()

        if row and check_password_hash(row["password_hash"], password):
            user = dict(row)
            user.pop("password_hash", None)
            return user

        return None

    finally:
        conn.close()


def get_user_by_id(user_id):
    if not user_id:
        return None

    conn = get_connection()

    try:
        row = execute(
            conn,
            """
            SELECT id, full_name, email, role, phone, location,
                   preferred_language, created_at
            FROM users WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:
        conn.close()


def update_user_language(user_id, language):
    """
    Save a user's website language preference.

    Returns True when the user row was updated, otherwise False.
    """

    language = str(language or "").strip().lower()

    if language not in SUPPORTED_LANGUAGES or not user_id:
        return False

    conn = get_connection()

    try:
        cursor = execute(
            conn,
            """
            UPDATE users
            SET preferred_language = ?
            WHERE id = ?
            """,
            (language, user_id)
        )

        conn.commit()
        return cursor.rowcount > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ---------- Marketplace helpers ----------

def create_listing(user_id, data):
    conn = get_connection()

    try:
        new_id = insert_and_get_id(
            conn,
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
                data.get("contact_phone", "")
            )
        )

        conn.commit()
        return new_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_listings(search="", category="", status="available",
                 include_contact=False):

    conn = get_connection()

    try:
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
            clauses.append(
                "(l.crop_name LIKE ? OR l.location LIKE ? "
                "OR l.description LIKE ?)"
            )
            params.extend([like, like, like])

        where_sql = (
            f"WHERE {' AND '.join(clauses)}" if clauses else ""
        )

        rows = execute(
            conn,
            f"""
            SELECT l.*, u.full_name AS seller_name,
                   u.location AS seller_location,
                   u.phone AS seller_phone,
                   u.email AS seller_email,
                   (SELECT COUNT(*) FROM inquiries i
                    WHERE i.listing_id = l.id) AS inquiry_count
            FROM listings l
            JOIN users u ON l.user_id = u.id
            {where_sql}
            ORDER BY l.created_at DESC
            """,
            params
        ).fetchall()

        results = []

        for row in rows:
            item = dict(row)

            if not include_contact:
                item["contact_phone"] = None
                item["seller_phone"] = None
                item["seller_email"] = None

            results.append(item)

        return results

    finally:
        conn.close()


def update_listing_status(listing_id, user_id, status):
    if status not in ("available", "sold"):
        return False

    conn = get_connection()

    try:
        cur = execute(
            conn,
            """
            UPDATE listings SET status = ?
            WHERE id = ? AND user_id = ?
            """,
            (status, listing_id, user_id)
        )

        conn.commit()
        return cur.rowcount > 0

    finally:
        conn.close()


def delete_listing(listing_id, user_id):
    conn = get_connection()

    try:
        cur = execute(
            conn,
            "DELETE FROM listings WHERE id = ? AND user_id = ?",
            (listing_id, user_id)
        )

        conn.commit()
        return cur.rowcount > 0

    finally:
        conn.close()


def create_inquiry(listing_id, buyer_id, message,
                   offered_price=None, buyer_phone=""):

    conn = get_connection()

    try:
        listing = execute(
            conn,
            "SELECT id, user_id FROM listings WHERE id = ?",
            (listing_id,)
        ).fetchone()

        if not listing:
            return None, "Listing not found."

        if listing["user_id"] == buyer_id:
            return None, (
                "You cannot send a buyer inquiry on your own listing."
            )

        inquiry_id = insert_and_get_id(
            conn,
            """
            INSERT INTO inquiries (
                listing_id, buyer_id, message, offered_price, buyer_phone
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                listing_id,
                buyer_id,
                message.strip(),
                offered_price,
                buyer_phone.strip()
            )
        )

        conn.commit()
        return inquiry_id, None

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_inquiries_for_user(user_id):
    conn = get_connection()

    try:
        received = execute(
            conn,
            """
            SELECT i.*, l.crop_name, l.unit, l.expected_price,
                   u.full_name AS buyer_name, u.email AS buyer_email
            FROM inquiries i
            JOIN listings l ON i.listing_id = l.id
            JOIN users u ON i.buyer_id = u.id
            WHERE l.user_id = ?
            ORDER BY i.created_at DESC
            """,
            (user_id,)
        ).fetchall()

        sent = execute(
            conn,
            """
            SELECT i.*, l.crop_name, l.unit, l.expected_price,
                   l.location, u.full_name AS seller_name
            FROM inquiries i
            JOIN listings l ON i.listing_id = l.id
            JOIN users u ON l.user_id = u.id
            WHERE i.buyer_id = ?
            ORDER BY i.created_at DESC
            """,
            (user_id,)
        ).fetchall()

        return [dict(r) for r in received], [dict(s) for s in sent]

    finally:
        conn.close()


# ---------- Crop prediction logging ----------

def log_prediction(user_id, payload, recommended_crop, confidence,
                   input_note="Manual / Lab input"):

    conn = get_connection()

    try:
        execute(
            conn,
            """
            INSERT INTO crop_predictions (
                user_id, nitrogen, phosphorus, potassium, temperature,
                humidity, ph, rainfall, recommended_crop, confidence,
                input_note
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
                input_note
            )
        )

        conn.commit()

    finally:
        conn.close()


def get_recent_predictions(limit=6):
    conn = get_connection()

    try:
        rows = execute(
            conn,
            """
            SELECT id, nitrogen, phosphorus, potassium, temperature,
                   humidity, ph, rainfall, recommended_crop,
                   confidence, input_note, created_at
            FROM crop_predictions
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return [dict(r) for r in rows]

    finally:
        conn.close()


# ---------- Irrigation logging ----------

def log_irrigation_check(user_id, result):
    conn = get_connection()

    try:
        execute(
            conn,
            """
            INSERT INTO irrigation_logs (
                user_id, crop, soil_type, growth_stage, moisture,
                moisture_source, temperature, temperature_source,
                humidity, humidity_source, rainfall, raw_sensor_value,
                condition_label, advisory, is_critical_stage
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
                1 if result["is_critical_stage"] else 0
            )
        )

        conn.commit()

    finally:
        conn.close()


def get_recent_irrigation_logs(limit=6):
    conn = get_connection()

    try:
        rows = execute(
            conn,
            """
            SELECT * FROM irrigation_logs
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return [dict(r) for r in rows]

    finally:
        conn.close()


# ---------- ESP32 sensor readings ----------

def log_sensor_reading(reading):
    conn = get_connection()

    try:
        execute(
            conn,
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
                reading.get("humidity_samples", 0)
            )
        )

        conn.commit()

    finally:
        conn.close()


def get_latest_sensor_reading():
    conn = get_connection()

    try:
        row = execute(
            conn,
            """
            SELECT * FROM sensor_readings
            ORDER BY created_at DESC LIMIT 1
            """
        ).fetchone()

        return dict(row) if row else None

    finally:
        conn.close()


# ---------- Dashboard statistics ----------

def get_dashboard_counts():
    conn = get_connection()

    try:
        queries = {
            "predictions": "SELECT COUNT(*) AS total FROM crop_predictions",
            "irrigation_checks": "SELECT COUNT(*) AS total FROM irrigation_logs",
            "active_listings": (
                "SELECT COUNT(*) AS total FROM listings "
                "WHERE status = 'available'"
            ),
            "total_listings": "SELECT COUNT(*) AS total FROM listings",
            "users": "SELECT COUNT(*) AS total FROM users",
            "sensor_captures": "SELECT COUNT(*) AS total FROM sensor_readings"
        }

        counts = {}

        for key, query in queries.items():
            row = execute(conn, query).fetchone()
            counts[key] = row["total"]

        return counts

    finally:
        conn.close()
