"""
Database connection manager and schema initializer for Digital Twin for Personal Health.
Uses SQLite with field-level encryption support, satisfying NFR-02, NFR-03, NFR-04, NFR-05.
"""
import os
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from app.config import settings
from app.database.crypto import hash_password, encrypt_data

def get_connection() -> sqlite3.Connection:
    """Returns an active SQLite connection with WAL mode and row factory enabled."""
    conn = sqlite3.connect(settings.DB_PATH, timeout=30.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    if not os.getenv("VERCEL"):
        try:
            conn.execute("PRAGMA journal_mode = WAL;")
        except sqlite3.Error:
            pass
    conn.execute("PRAGMA busy_timeout = 10000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """Initializes database tables if they do not exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Users Table (FR-01, FR-14, FR-16, NFR-03, NFR-04)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'user',
        is_active INTEGER NOT NULL DEFAULT 1,
        failed_login_count INTEGER NOT NULL DEFAULT 0,
        lockout_until TEXT NULL,
        created_at TEXT NOT NULL,
        deleted_at TEXT NULL
    );
    """)

    # 2. Consents Table (FR-02, US-02)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS consents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL UNIQUE,
        has_consented INTEGER NOT NULL DEFAULT 0,
        consent_date TEXT NULL,
        withdrawn_date TEXT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)

    # 3. Wearable Connections (FR-03, US-03, NFR-08)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS wearable_connections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL UNIQUE,
        provider TEXT NOT NULL,
        device_name TEXT,
        access_token_enc TEXT,
        is_connected INTEGER NOT NULL DEFAULT 0,
        last_sync_time TEXT NULL,
        sync_status TEXT DEFAULT 'IDLE',
        failed_attempts INTEGER DEFAULT 0,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)

    # 4. Health Metrics Table (FR-04, FR-05, NFR-02, NFR-05)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS health_metrics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        timestamp TEXT NOT NULL,
        date_str TEXT NOT NULL,
        heart_rate REAL,
        resting_heart_rate REAL,
        sleep_duration REAL,
        steps INTEGER,
        is_cleaned INTEGER DEFAULT 1,
        is_missing INTEGER DEFAULT 0,
        raw_data_enc TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_metrics_user_date ON health_metrics(user_id, date_str);")

    # 5. Personal Baselines Table (FR-06, FR-07, US-06)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS personal_baselines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL UNIQUE,
        days_accumulated INTEGER DEFAULT 0,
        is_established INTEGER DEFAULT 0,
        avg_heart_rate REAL,
        hr_min REAL,
        hr_max REAL,
        avg_resting_hr REAL,
        rhr_min REAL,
        rhr_max REAL,
        avg_sleep_hours REAL,
        sleep_min REAL,
        sleep_max REAL,
        avg_steps REAL,
        steps_min REAL,
        steps_max REAL,
        last_calculated TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)

    # 6. Anomalies Table (FR-09, US-09)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS anomalies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        metric_name TEXT NOT NULL,
        observed_value REAL NOT NULL,
        expected_range TEXT NOT NULL,
        deviation_score REAL NOT NULL,
        severity TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)

    # 7. In-App Alerts Table (FR-10, US-10)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        anomaly_id INTEGER,
        message TEXT NOT NULL,
        alert_type TEXT DEFAULT 'IN_APP',
        is_read INTEGER DEFAULT 0,
        email_sent INTEGER DEFAULT 0,
        created_at TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY(anomaly_id) REFERENCES anomalies(id) ON DELETE CASCADE
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_alerts_user_time ON alerts(user_id, created_at DESC);")

    # 8. Doctor Shares Table (FR-12, US-12, NFR-04)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS doctor_shares (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        doctor_email TEXT NOT NULL,
        is_active INTEGER DEFAULT 1,
        created_at TEXT NOT NULL,
        revoked_at TEXT NULL,
        FOREIGN KEY(patient_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)

    # 9. User Settings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_settings (
        user_id INTEGER PRIMARY KEY,
        email_alerts_enabled INTEGER DEFAULT 1,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)

    conn.commit()
    conn.close()

def seed_demo_data():
    """Seeds default accounts and a 30-day rich wearable health dataset for demonstration."""
    conn = get_connection()
    cursor = conn.cursor()

    # Create Demo Accounts
    users_data = [
        ("Demo Patient (Muntasha & Zuhaib)", "user@digitaltwin.io", "Password123!", "user"),
        ("Dr. Sarah Vance, MD", "doctor@hospital.org", "DoctorPass123!", "doctor"),
        ("System Administrator", "admin@digitaltwin.io", "AdminPass123!", "admin")
    ]

    now_iso = datetime.now().isoformat()
    for name, email, pwd, role in users_data:
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        row = cursor.fetchone()
        if not row:
            hashed = hash_password(pwd)
            cursor.execute("""
            INSERT INTO users (name, email, password_hash, role, is_active, created_at)
            VALUES (?, ?, ?, ?, 1, ?)
            """, (name, email, hashed, role, now_iso))
            uid = cursor.lastrowid
            
            # Seed consent for the primary demo user
            cursor.execute("""
            INSERT INTO consents (user_id, has_consented, consent_date)
            VALUES (?, 1, ?)
            """, (uid, now_iso))

            cursor.execute("""
            INSERT INTO user_settings (user_id, email_alerts_enabled)
            VALUES (?, 1)
            """, (uid,))

            if role == "user":
                # Connect wearable
                token_enc = encrypt_data("mock_oauth_bearer_token_xyz987")
                cursor.execute("""
                INSERT INTO wearable_connections 
                (user_id, provider, device_name, access_token_enc, is_connected, last_sync_time, sync_status)
                VALUES (?, 'google_health', 'Fitbit Sense 2 / Google Health', ?, 1, ?, 'SUCCESS')
                """, (uid, token_enc, now_iso))

                # Share with doctor
                cursor.execute("""
                INSERT INTO doctor_shares (patient_id, doctor_email, is_active, created_at)
                VALUES (?, 'doctor@hospital.org', 1, ?)
                """, (uid, now_iso))

    conn.commit()

    # Populate 30 days of continuous biometric data for user@digitaltwin.io to build full 14-day baseline + trends
    cursor.execute("SELECT id FROM users WHERE email = 'user@digitaltwin.io'")
    user_row = cursor.fetchone()
    if user_row:
        user_id = user_row["id"]
        cursor.execute("SELECT COUNT(*) as cnt FROM health_metrics WHERE user_id = ?", (user_id,))
        count = cursor.fetchone()["cnt"]
        if count == 0:
            import random
            from app.data_processing.cleaner import clean_and_validate_record
            from app.ml_models.baseline_engine import calculate_baseline_for_user

            base_date = datetime.now().date() - timedelta(days=30)
            for d in range(30):
                curr_date = base_date + timedelta(days=d)
                curr_iso = datetime.combine(curr_date, datetime.min.time()).isoformat()
                
                # Normal distributions
                # HR: 72 bpm, RHR: 62 bpm, Sleep: 7.4h, Steps: 8500
                rhr = round(random.gauss(62.0, 2.5), 1)
                hr = round(rhr + random.uniform(10, 20), 1)
                sleep = round(random.gauss(7.4, 0.7), 2)
                steps = int(random.gauss(8800, 1200))

                # Inject an anomaly on day 27 (elevated RHR and steep sleep deficit)
                if d == 27:
                    rhr = 78.5  # Significant spike
                    hr = 95.0
                    sleep = 4.2 # Severe sleep debt
                    steps = 3100

                # Encrypt raw data
                raw_payload = f'{{"device":"Fitbit Sense 2","hr":{hr},"rhr":{rhr},"sleep":{sleep},"steps":{steps}}}'
                raw_enc = encrypt_data(raw_payload)

                cursor.execute("""
                INSERT INTO health_metrics 
                (user_id, timestamp, date_str, heart_rate, resting_heart_rate, sleep_duration, steps, is_cleaned, is_missing, raw_data_enc)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1, 0, ?)
                """, (user_id, curr_iso, curr_date.isoformat(), hr, rhr, sleep, steps, raw_enc))

            conn.commit()
            conn.close()

            # Recalibrate baseline and anomalies
            calculate_baseline_for_user(user_id)
            return

    conn.close()
