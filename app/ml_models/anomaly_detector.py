"""
Machine Learning Anomaly Detection & Alert Dispatch Engine.
Satisfies:
- FR-09: Mark measurements that deviate significantly from the baseline as anomalies.
- US-09: Deviation detection against established baseline bounds; detailed anomaly telemetry.
- FR-10: In-app alerts, email dispatch logging, and newest-first chronological history.
- NFR-07: Anomaly alert created within 5 minutes of new data being imported.
"""
from datetime import datetime
from typing import Dict, List, Optional
from app.database.db import get_connection

def evaluate_anomalies_for_metric(user_id: int, metric_name: str, value: float, timestamp: str) -> Optional[Dict]:
    """
    Compares an observed measurement against the user's established personal baseline.
    If the value falls outside the [min, max] range, generates an Anomaly record
    and dispatches an In-App Alert (and simulates email delivery if enabled).
    """
    if value is None:
        return None

    conn = get_connection()
    cursor = conn.cursor()

    # Fetch established baseline
    cursor.execute("""
    SELECT is_established, avg_heart_rate, hr_min, hr_max,
           avg_resting_hr, rhr_min, rhr_max,
           avg_sleep_hours, sleep_min, sleep_max,
           avg_steps, steps_min, steps_max
    FROM personal_baselines
    WHERE user_id = ?
    """, (user_id,))
    baseline = cursor.fetchone()

    if not baseline or not baseline["is_established"]:
        conn.close()
        return None  # Cannot detect deviation without established baseline (FR-09)

    # Determine bounds based on metric
    bounds_map = {
        "heart_rate": (baseline["avg_heart_rate"], baseline["hr_min"], baseline["hr_max"], "bpm"),
        "resting_heart_rate": (baseline["avg_resting_hr"], baseline["rhr_min"], baseline["rhr_max"], "bpm"),
        "sleep_duration": (baseline["avg_sleep_hours"], baseline["sleep_min"], baseline["sleep_max"], "hours"),
        "steps": (baseline["avg_steps"], baseline["steps_min"], baseline["steps_max"], "steps")
    }

    if metric_name not in bounds_map:
        conn.close()
        return None

    mean_val, min_val, max_val, unit = bounds_map[metric_name]
    if min_val is None or max_val is None or mean_val is None:
        conn.close()
        return None

    # Check if value deviates outside baseline range (US-09)
    is_anomaly = False
    severity = "Mild"
    deviation_score = 0.0

    if value < min_val:
        is_anomaly = True
        diff = min_val - value
        deviation_score = round(diff / (max(1.0, mean_val * 0.1)), 2)
        severity = "High" if deviation_score >= 3.0 else ("Moderate" if deviation_score >= 1.5 else "Mild")
    elif value > max_val:
        is_anomaly = True
        diff = value - max_val
        deviation_score = round(diff / (max(1.0, mean_val * 0.1)), 2)
        severity = "High" if deviation_score >= 3.0 else ("Moderate" if deviation_score >= 1.5 else "Mild")

    if not is_anomaly:
        conn.close()
        return None # Within range -> No anomaly created (US-09)

    # Insert Anomaly Record
    range_str = f"{min_val} - {max_val} {unit}"
    cursor.execute("""
    INSERT INTO anomalies (user_id, metric_name, observed_value, expected_range, deviation_score, severity, timestamp)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, metric_name, value, range_str, deviation_score, severity, timestamp))
    anomaly_id = cursor.lastrowid

    # Format human-readable alert message
    metric_display = metric_name.replace("_", " ").title()
    alert_msg = (
        f"Significant {metric_display} deviation detected: observed {value} {unit} "
        f"(personal baseline: {range_str}, severity: {severity})."
    )

    # Check email alerts preference
    cursor.execute("SELECT email_alerts_enabled FROM user_settings WHERE user_id = ?", (user_id,))
    pref_row = cursor.fetchone()
    email_enabled = pref_row["email_alerts_enabled"] if pref_row else 1

    # Simulate email dispatch
    email_sent = 0
    if email_enabled:
        email_sent = 1
        # In production, dispatch via SMTP/SendGrid. For local demo, log to console.
        print(f"[EMAIL NOTIFICATION DISPATCHED] To user {user_id}: {alert_msg}")

    # Insert In-App Alert (FR-10, US-10)
    cursor.execute("""
    INSERT INTO alerts (user_id, anomaly_id, message, alert_type, is_read, email_sent, created_at)
    VALUES (?, ?, ?, 'IN_APP', 0, ?, ?)
    """, (user_id, anomaly_id, alert_msg, email_sent, datetime.now().isoformat()))
    alert_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return {
        "anomaly_id": anomaly_id,
        "alert_id": alert_id,
        "metric_name": metric_name,
        "observed_value": value,
        "expected_range": range_str,
        "severity": severity,
        "deviation_score": deviation_score,
        "alert_message": alert_msg,
        "email_sent": bool(email_sent),
        "timestamp": timestamp
    }
