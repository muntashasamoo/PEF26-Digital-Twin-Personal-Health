"""
Personal Baseline Machine Learning & Statistical Engine.
Satisfies:
- FR-06: Build a personal baseline once 14 days of valid data are available and show how many days remain.
- US-06:
    * Given < 14 days, dashboard indicates remaining days until calibration.
    * Given >= 14 days, calculates personal biometric baselines (mean, normal boundaries).
    * Given new data, automatically updates the baseline.
"""
import math
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from app.config import settings
from app.database.db import get_connection

def calculate_baseline_for_user(user_id: int) -> Dict:
    """
    Queries valid historical health records for the user.
    If >= 14 days, computes statistical baseline parameters and stores in `personal_baselines`.
    If < 14 days, updates `days_accumulated` and sets `is_established = 0`.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Query distinct daily records that have at least one valid metric
    cursor.execute("""
    SELECT date_str, heart_rate, resting_heart_rate, sleep_duration, steps
    FROM health_metrics
    WHERE user_id = ? AND (heart_rate IS NOT NULL OR resting_heart_rate IS NOT NULL OR sleep_duration IS NOT NULL OR steps IS NOT NULL)
    GROUP BY date_str
    ORDER BY date_str ASC
    """, (user_id,))
    rows = cursor.fetchall()
    days_count = len(rows)

    is_established = 1 if days_count >= settings.MIN_BASELINE_DAYS else 0
    days_remaining = max(0, settings.MIN_BASELINE_DAYS - days_count)

    if not is_established:
        # Update or insert partial baseline
        cursor.execute("""
        INSERT INTO personal_baselines (user_id, days_accumulated, is_established, last_calculated)
        VALUES (?, ?, 0, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            days_accumulated = excluded.days_accumulated,
            is_established = 0,
            last_calculated = excluded.last_calculated
        """, (user_id, days_count, datetime.now().isoformat()))
        conn.commit()
        conn.close()

        return {
            "is_established": False,
            "days_accumulated": days_count,
            "days_remaining": days_remaining,
            "message": f"Personal baseline is calibrating: {days_count}/{settings.MIN_BASELINE_DAYS} days collected. {days_remaining} days remaining."
        }

    # Extract metrics
    hrs = [r["heart_rate"] for r in rows if r["heart_rate"] is not None]
    rhrs = [r["resting_heart_rate"] for r in rows if r["resting_heart_rate"] is not None]
    sleeps = [r["sleep_duration"] for r in rows if r["sleep_duration"] is not None]
    steps_list = [r["steps"] for r in rows if r["steps"] is not None]

    def stats(data: List[float], default_mean: float, default_sd: float) -> Tuple[float, float, float]:
        if len(data) < 2:
            return default_mean, round(default_mean - 2 * default_sd, 1), round(default_mean + 2 * default_sd, 1)
        mean_val = sum(data) / len(data)
        variance = sum((x - mean_val) ** 2 for x in data) / (len(data) - 1)
        sd = math.sqrt(variance)
        # Normal personal baseline boundaries (approx 95% confidence interval: Mean ± 2 * SD)
        min_bound = round(max(0.0, mean_val - (2.0 * sd)), 1)
        max_bound = round(mean_val + (2.0 * sd), 1)
        return round(mean_val, 1), min_bound, max_bound

    avg_hr, hr_min, hr_max = stats(hrs, 72.0, 8.0)
    avg_rhr, rhr_min, rhr_max = stats(rhrs, 62.0, 4.0)
    avg_sleep, sleep_min, sleep_max = stats(sleeps, 7.5, 1.0)
    avg_st, st_min, st_max = stats(steps_list, 8000.0, 2000.0)

    now_iso = datetime.now().isoformat()
    cursor.execute("""
    INSERT INTO personal_baselines (
        user_id, days_accumulated, is_established,
        avg_heart_rate, hr_min, hr_max,
        avg_resting_hr, rhr_min, rhr_max,
        avg_sleep_hours, sleep_min, sleep_max,
        avg_steps, steps_min, steps_max,
        last_calculated
    ) VALUES (?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(user_id) DO UPDATE SET
        days_accumulated = excluded.days_accumulated,
        is_established = 1,
        avg_heart_rate = excluded.avg_heart_rate,
        hr_min = excluded.hr_min,
        hr_max = excluded.hr_max,
        avg_resting_hr = excluded.avg_resting_hr,
        rhr_min = excluded.rhr_min,
        rhr_max = excluded.rhr_max,
        avg_sleep_hours = excluded.avg_sleep_hours,
        sleep_min = excluded.sleep_min,
        sleep_max = excluded.sleep_max,
        avg_steps = excluded.avg_steps,
        steps_min = excluded.steps_min,
        steps_max = excluded.steps_max,
        last_calculated = excluded.last_calculated
    """, (
        user_id, days_count,
        avg_hr, hr_min, hr_max,
        avg_rhr, rhr_min, rhr_max,
        avg_sleep, sleep_min, sleep_max,
        avg_st, st_min, st_max,
        now_iso
    ))

    conn.commit()
    conn.close()

    return {
        "is_established": True,
        "days_accumulated": days_count,
        "days_remaining": 0,
        "baseline": {
            "heart_rate": {"mean": avg_hr, "min": hr_min, "max": hr_max, "unit": "bpm"},
            "resting_heart_rate": {"mean": avg_rhr, "min": rhr_min, "max": rhr_max, "unit": "bpm"},
            "sleep_duration": {"mean": avg_sleep, "min": sleep_min, "max": sleep_max, "unit": "hours"},
            "steps": {"mean": avg_st, "min": st_min, "max": st_max, "unit": "steps/day"}
        },
        "last_calculated": now_iso
    }
