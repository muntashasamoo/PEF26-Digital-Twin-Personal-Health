"""
Automated Unit Tests for Personal Baseline Machine Learning & 14-Day Threshold Rule.
Satisfies:
- FR-06: The system shall build a personal baseline once 14 days of valid data are available
         and show how many days remain until then.
- US-06:
    * Given < 14 days, dashboard indicates remaining days.
    * Given 14 days, baseline is created with statistical boundaries.
    * Given new data, baseline is automatically updated.
"""
from datetime import datetime, timedelta
from app.database.db import get_connection
from app.ml_models.baseline_engine import calculate_baseline_for_user

def test_baseline_insufficient_days_rule():
    # Setup test user with 5 days of data
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE email = 'baseline_user@test.io'")
    conn.commit()
    cursor.execute("""
    INSERT INTO users (name, email, password_hash, role, is_active, created_at)
    VALUES ('Baseline Test User', 'baseline_user@test.io', 'dummy_hash', 'user', 1, datetime('now'))
    """)
    user_id = cursor.lastrowid

    # Insert 5 days of records
    base_date = datetime.now().date() - timedelta(days=5)
    for i in range(5):
        d_str = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
        cursor.execute("""
        INSERT INTO health_metrics (user_id, timestamp, date_str, heart_rate, resting_heart_rate, sleep_duration, steps)
        VALUES (?, datetime('now'), ?, 70.0, 60.0, 7.5, 8000)
        """, (user_id, d_str))
    conn.commit()
    conn.close()

    res = calculate_baseline_for_user(user_id)
    assert res["is_established"] is False
    assert res["days_accumulated"] == 5
    assert res["days_remaining"] == 9, "Expected 14 - 5 = 9 days remaining (FR-06)"

def test_baseline_established_at_14_days_rule():
    # Setup user with 14 days of data
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE email = 'user_14d@test.io'")
    conn.commit()
    cursor.execute("""
    INSERT INTO users (name, email, password_hash, role, is_active, created_at)
    VALUES ('14 Day User', 'user_14d@test.io', 'dummy_hash', 'user', 1, datetime('now'))
    """)
    user_id = cursor.lastrowid

    base_date = datetime.now().date() - timedelta(days=14)
    for i in range(14):
        d_str = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
        val = 62.0 + (i % 3 - 1.0)
        cursor.execute("""
        INSERT INTO health_metrics (user_id, timestamp, date_str, heart_rate, resting_heart_rate, sleep_duration, steps)
        VALUES (?, datetime('now'), ?, 72.0, ?, 7.8, 9000)
        """, (user_id, d_str, val))
    conn.commit()
    conn.close()

    res = calculate_baseline_for_user(user_id)
    assert res["is_established"] is True
    assert res["days_accumulated"] == 14
    assert res["days_remaining"] == 0
    assert "baseline" in res
    assert 61.5 <= res["baseline"]["resting_heart_rate"]["mean"] <= 62.5
    assert res["baseline"]["resting_heart_rate"]["min"] < res["baseline"]["resting_heart_rate"]["mean"]
    assert res["baseline"]["resting_heart_rate"]["max"] > res["baseline"]["resting_heart_rate"]["mean"]
