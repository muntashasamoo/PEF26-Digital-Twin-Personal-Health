"""
Wearables API Connector & Synthetic Telemetry Generator.
Supports:
- Fitbit / Google Health API
- Oura Cloud API
- WHOOP API
- Apple HealthKit export schemas

Satisfies:
- FR-03: Connect and disconnect wearable account through Wearables API.
- US-03: Status tracking, token storage, disconnection isolation.
- FR-04: Automatic 60-min sync and manual "Sync Now" ingestion with retry logic (NFR-08).
- FR-02: Enforces consent prerequisite.
"""
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from app.config import settings
from app.database.crypto import encrypt_data, decrypt_data
from app.database.db import get_connection
from app.data_processing.cleaner import clean_and_validate_record
from app.ml_models.baseline_engine import calculate_baseline_for_user
from app.ml_models.anomaly_detector import evaluate_anomalies_for_metric

SUPPORTED_PROVIDERS = {
    "google_health": "Google Health & Fitbit Web API",
    "oura": "Oura Ring Cloud API v2",
    "whoop": "WHOOP Developer API v1",
    "apple_health": "Apple HealthKit Bridge"
}

def generate_synthetic_wearable_day(target_date: datetime.date, inject_outlier: bool = False) -> Dict:
    """Generates realistic physiological time series telemetry for testing and evaluation."""
    if inject_outlier:
        # Outlier day for testing anomaly detection (e.g., intense stress, illness, high RHR, low sleep)
        rhr = round(random.uniform(79.0, 88.0), 1)
        hr = round(rhr + random.uniform(15.0, 25.0), 1)
        sleep = round(random.uniform(3.5, 4.8), 2)
        steps = random.randint(2000, 4000)
    else:
        # Normal physiological distribution
        rhr = round(random.gauss(62.0, 2.8), 1)
        hr = round(rhr + random.uniform(10.0, 18.0), 1)
        sleep = round(random.gauss(7.4, 0.65), 2)
        steps = int(random.gauss(8500, 1500))

    return {
        "timestamp": datetime.combine(target_date, datetime.min.time()).isoformat(),
        "date_str": target_date.strftime("%Y-%m-%d"),
        "heart_rate": hr,
        "resting_heart_rate": rhr,
        "sleep_duration": max(0.5, sleep),
        "steps": max(100, steps)
    }

def connect_wearable_account(user_id: int, provider: str, device_name: Optional[str] = None) -> Dict:
    """Connects wearable account after verifying consent (FR-02, FR-03)."""
    conn = get_connection()
    cursor = conn.cursor()

    # Check consent
    cursor.execute("SELECT has_consented FROM consents WHERE user_id = ?", (user_id,))
    consent_row = cursor.fetchone()
    if not consent_row or not consent_row["has_consented"]:
        conn.close()
        return {"success": False, "error": "Consent required. You must grant data collection consent before connecting a wearable (FR-02)."}

    if provider not in SUPPORTED_PROVIDERS:
        conn.close()
        return {"success": False, "error": f"Unsupported provider: {provider}."}

    dev_name = device_name or f"{SUPPORTED_PROVIDERS[provider]} Sensor"
    mock_token = f"oauth_token_{provider}_{random.randint(100000, 999999)}"
    token_enc = encrypt_data(mock_token)
    now_iso = datetime.now().isoformat()

    cursor.execute("""
    INSERT INTO wearable_connections (user_id, provider, device_name, access_token_enc, is_connected, last_sync_time, sync_status, failed_attempts)
    VALUES (?, ?, ?, ?, 1, ?, 'IDLE', 0)
    ON CONFLICT(user_id) DO UPDATE SET
        provider = excluded.provider,
        device_name = excluded.device_name,
        access_token_enc = excluded.access_token_enc,
        is_connected = 1,
        last_sync_time = excluded.last_sync_time,
        sync_status = 'IDLE',
        failed_attempts = 0
    """, (user_id, provider, dev_name, token_enc, now_iso))

    conn.commit()
    conn.close()
    return {"success": True, "message": f"Successfully connected to {dev_name}!", "status": "Connected"}

def disconnect_wearable_account(user_id: int) -> Dict:
    """Disconnects wearable account (US-03: Given I disconnect, system does not import)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE wearable_connections
    SET is_connected = 0, access_token_enc = NULL, sync_status = 'DISCONNECTED'
    WHERE user_id = ?
    """, (user_id,))
    conn.commit()
    conn.close()
    return {"success": True, "message": "Wearable disconnected successfully.", "status": "Not connected"}

def sync_wearable_data(user_id: int, days_to_sync: int = 1, simulate_failure: bool = False) -> Dict:
    """
    Ingests wearable time-series metrics.
    Satisfies FR-04, US-04, and NFR-08 (retries up to 3 times on failure).
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Verify connection & consent
    cursor.execute("SELECT has_consented FROM consents WHERE user_id = ?", (user_id,))
    c_row = cursor.fetchone()
    if not c_row or not c_row["has_consented"]:
        conn.close()
        return {"success": False, "error": "Cannot sync: Consent is withdrawn or missing."}

    cursor.execute("SELECT * FROM wearable_connections WHERE user_id = ?", (user_id,))
    wearable = cursor.fetchone()
    if not wearable or not wearable["is_connected"]:
        conn.close()
        return {"success": False, "error": "Cannot sync: No wearable is currently connected."}

    # Simulate Retry Mechanism (NFR-08: retried up to 3 times)
    attempts = 0
    max_retries = settings.MAX_SYNC_RETRIES
    success = False

    while attempts < max_retries:
        attempts += 1
        if simulate_failure and attempts < max_retries:
            continue  # retry
        elif simulate_failure and attempts == max_retries:
            # record failure
            cursor.execute("""
            UPDATE wearable_connections 
            SET sync_status = 'FAILED', failed_attempts = failed_attempts + ?
            WHERE user_id = ?
            """, (attempts, user_id))
            conn.commit()
            conn.close()
            return {"success": False, "error": f"Wearables API sync failed after {max_retries} retry attempts."}
        else:
            success = True
            break

    # Ingestion: generate fresh telemetry
    now = datetime.now()
    ingested_count = 0
    anomalies_detected = []

    for d in range(days_to_sync):
        target_date = (now - timedelta(days=d)).date()
        raw_reading = generate_synthetic_wearable_day(target_date, inject_outlier=(random.random() < 0.2))
        
        # Clean and validate (FR-05, US-05)
        cleaned, warnings = clean_and_validate_record(raw_reading)
        
        # Encrypt raw payload at rest (NFR-02)
        raw_enc = encrypt_data(str(raw_reading))

        # Check existing to prevent duplicates (FR-05)
        cursor.execute("SELECT id FROM health_metrics WHERE user_id = ? AND date_str = ?", (user_id, cleaned["date_str"]))
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute("""
            UPDATE health_metrics 
            SET timestamp = ?, heart_rate = ?, resting_heart_rate = ?, sleep_duration = ?, steps = ?, raw_data_enc = ?
            WHERE id = ?
            """, (cleaned["timestamp"], cleaned["heart_rate"], cleaned["resting_heart_rate"], cleaned["sleep_duration"], cleaned["steps"], raw_enc, existing["id"]))
        else:
            cursor.execute("""
            INSERT INTO health_metrics 
            (user_id, timestamp, date_str, heart_rate, resting_heart_rate, sleep_duration, steps, is_cleaned, is_missing, raw_data_enc)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, 0, ?)
            """, (user_id, cleaned["timestamp"], cleaned["date_str"], cleaned["heart_rate"], cleaned["resting_heart_rate"], cleaned["sleep_duration"], cleaned["steps"], raw_enc))
        
        ingested_count += 1

    # Update wearable connection sync timestamp
    now_iso = now.isoformat()
    cursor.execute("""
    UPDATE wearable_connections
    SET last_sync_time = ?, sync_status = 'SUCCESS', failed_attempts = 0
    WHERE user_id = ?
    """, (now_iso, user_id))

    conn.commit()
    conn.close()

    # Now evaluate anomalies safely after transaction is committed
    for d in range(days_to_sync):
        target_date = (now - timedelta(days=d)).date().strftime("%Y-%m-%d")
        conn_check = get_connection()
        c_check = conn_check.cursor()
        c_check.execute("SELECT timestamp, resting_heart_rate, sleep_duration FROM health_metrics WHERE user_id = ? AND date_str = ?", (user_id, target_date))
        rec = c_check.fetchone()
        conn_check.close()
        if rec:
            if rec["resting_heart_rate"] is not None:
                a = evaluate_anomalies_for_metric(user_id, "resting_heart_rate", rec["resting_heart_rate"], rec["timestamp"])
                if a: anomalies_detected.append(a)
            if rec["sleep_duration"] is not None:
                a = evaluate_anomalies_for_metric(user_id, "sleep_duration", rec["sleep_duration"], rec["timestamp"])
                if a: anomalies_detected.append(a)

    # Recalculate baseline dynamically (FR-06, US-06)
    baseline_result = calculate_baseline_for_user(user_id)

    return {
        "success": True,
        "message": f"Successfully imported {ingested_count} days of telemetry via {wearable['device_name']}.",
        "last_sync_time": now_iso,
        "records_ingested": ingested_count,
        "anomalies_flagged": len(anomalies_detected),
        "baseline_status": baseline_result
    }


def save_manual_health_entry(
    user_id: int,
    date_str: Optional[str] = None,
    steps: Optional[int] = None,
    heart_rate: Optional[float] = None,
    resting_heart_rate: Optional[float] = None,
    sleep_duration: Optional[float] = None,
) -> Dict:
    """
    Saves a user-entered daily health log (steps, HR, RHR, sleep) through the same
    cleaning, AES-256 encryption, anomaly detection, and baseline pipeline.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT has_consented FROM consents WHERE user_id = ?", (user_id,))
    c_row = cursor.fetchone()
    if not c_row or not c_row["has_consented"]:
        conn.close()
        return {"success": False, "error": "Consent required. Please grant data collection consent in Settings first (FR-02)."}

    target_date_str = date_str or datetime.now().strftime("%Y-%m-%d")
    try:
        target_dt = datetime.strptime(target_date_str, "%Y-%m-%d")
    except ValueError:
        conn.close()
        return {"success": False, "error": "Invalid date format. Expected YYYY-MM-DD."}

    raw_reading = {
        "timestamp": target_dt.isoformat(),
        "date_str": target_date_str,
        "heart_rate": heart_rate,
        "resting_heart_rate": resting_heart_rate,
        "sleep_duration": sleep_duration,
        "steps": steps,
    }
    cleaned, warnings = clean_and_validate_record(raw_reading)
    raw_enc = encrypt_data(str(raw_reading))

    cursor.execute("SELECT id FROM health_metrics WHERE user_id = ? AND date_str = ?", (user_id, cleaned["date_str"]))
    existing = cursor.fetchone()
    if existing:
        cursor.execute("""
        UPDATE health_metrics
        SET timestamp = ?,
            heart_rate = COALESCE(?, heart_rate),
            resting_heart_rate = COALESCE(?, resting_heart_rate),
            sleep_duration = COALESCE(?, sleep_duration),
            steps = COALESCE(?, steps),
            is_cleaned = 1,
            is_missing = 0,
            raw_data_enc = ?
        WHERE id = ?
        """, (
            cleaned["timestamp"],
            cleaned["heart_rate"],
            cleaned["resting_heart_rate"],
            cleaned["sleep_duration"],
            cleaned["steps"],
            raw_enc,
            existing["id"],
        ))
    else:
        cursor.execute("""
        INSERT INTO health_metrics
        (user_id, timestamp, date_str, heart_rate, resting_heart_rate, sleep_duration, steps, is_cleaned, is_missing, raw_data_enc)
        VALUES (?, ?, ?, ?, ?, ?, ?, 1, 0, ?)
        """, (
            user_id,
            cleaned["timestamp"],
            cleaned["date_str"],
            cleaned["heart_rate"],
            cleaned["resting_heart_rate"],
            cleaned["sleep_duration"],
            cleaned["steps"],
            raw_enc,
        ))

    conn.commit()
    conn.close()

    anomalies_detected = []
    if cleaned["resting_heart_rate"] is not None:
        a = evaluate_anomalies_for_metric(user_id, "resting_heart_rate", cleaned["resting_heart_rate"], cleaned["timestamp"])
        if a:
            anomalies_detected.append(a)
    if cleaned["sleep_duration"] is not None:
        a = evaluate_anomalies_for_metric(user_id, "sleep_duration", cleaned["sleep_duration"], cleaned["timestamp"])
        if a:
            anomalies_detected.append(a)

    baseline_result = calculate_baseline_for_user(user_id)

    return {
        "success": True,
        "message": f"Manual health entry saved for {cleaned['date_str']}.",
        "date": cleaned["date_str"],
        "warnings": warnings,
        "anomalies_flagged": len(anomalies_detected),
        "baseline_status": baseline_result,
    }
