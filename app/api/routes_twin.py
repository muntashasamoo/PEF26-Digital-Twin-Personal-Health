"""
Digital Twin Dashboard, Baseline Analytics, Trends, and Forecasting API Routes.
Satisfies:
- FR-06: 14-day baseline tracking and calibration progress.
- FR-07: Dashboard comparing latest measurements with user baseline ranges; highlighted anomalies.
- FR-08: 7-day and 30-day trend datasets for interactive Chart.js graphs.
- FR-11: 7-day predictive forecasting and health risk evaluation with contributing factors.
- FR-15: Medical disclaimer on dashboard and forecasts.
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from app.auth.service import get_current_user
from app.config import settings
from app.database.db import get_connection
from app.ml_models.baseline_engine import calculate_baseline_for_user
from app.ml_models.forecaster import generate_7day_forecast_and_risk

router = APIRouter(prefix="/twin", tags=["Digital Twin Analytics"])

@router.get("/dashboard")
def get_dashboard_summary(current_user: dict = Depends(get_current_user)):
    """
    Renders main digital twin view:
    - Current vitals vs learned personal baseline
    - Baseline calibration status & days remaining (14-day threshold)
    - Onboarding guidance if no data exist
    - Medical disclaimer (FR-15, US-15)
    """
    user_id = current_user["id"]
    conn = get_connection()
    cursor = conn.cursor()

    # Query latest health record
    cursor.execute("""
    SELECT date_str, timestamp, heart_rate, resting_heart_rate, sleep_duration, steps
    FROM health_metrics
    WHERE user_id = ?
    ORDER BY date_str DESC LIMIT 1
    """, (user_id,))
    latest = cursor.fetchone()

    # Query baseline record
    cursor.execute("SELECT * FROM personal_baselines WHERE user_id = ?", (user_id,))
    baseline = cursor.fetchone()

    # Count distinct days
    cursor.execute("SELECT COUNT(DISTINCT date_str) as cnt FROM health_metrics WHERE user_id = ?", (user_id,))
    days_count = cursor.fetchone()["cnt"]

    conn.close()

    # US-07: Given no data exist, a message explains how to connect a wearable
    if not latest:
        return {
            "has_data": False,
            "message": "No health telemetry recorded yet. Please connect your wearable device in the Wearables tab to begin streaming data and building your personal health twin.",
            "baseline_status": {
                "is_established": False,
                "days_accumulated": 0,
                "days_remaining": settings.MIN_BASELINE_DAYS,
                "progress_percentage": 0
            },
            "medical_disclaimer": settings.MEDICAL_DISCLAIMER
        }

    is_established = bool(baseline and baseline["is_established"])
    days_rem = max(0, settings.MIN_BASELINE_DAYS - days_count)
    progress_pct = min(100, int((days_count / settings.MIN_BASELINE_DAYS) * 100))

    def check_status(val, min_b, max_b):
        if val is None or min_b is None or max_b is None:
            return "NORMAL", False
        if val < min_b or val > max_b:
            return "DEVIATED", True
        return "NORMAL", False

    # Status check for each metric
    hr_status, hr_is_dev = check_status(
        latest["heart_rate"],
        baseline["hr_min"] if baseline else None,
        baseline["hr_max"] if baseline else None
    )
    rhr_status, rhr_is_dev = check_status(
        latest["resting_heart_rate"],
        baseline["rhr_min"] if baseline else None,
        baseline["rhr_max"] if baseline else None
    )
    sleep_status, sleep_is_dev = check_status(
        latest["sleep_duration"],
        baseline["sleep_min"] if baseline else None,
        baseline["sleep_max"] if baseline else None
    )
    steps_status, steps_is_dev = check_status(
        latest["steps"],
        baseline["steps_min"] if baseline else None,
        baseline["steps_max"] if baseline else None
    )

    return {
        "has_data": True,
        "latest_observation": {
            "date": latest["date_str"],
            "timestamp": latest["timestamp"],
            "heart_rate": {"value": latest["heart_rate"], "unit": "bpm", "status": hr_status, "is_highlighted": hr_is_dev},
            "resting_heart_rate": {"value": latest["resting_heart_rate"], "unit": "bpm", "status": rhr_status, "is_highlighted": rhr_is_dev},
            "sleep_duration": {"value": latest["sleep_duration"], "unit": "hours", "status": sleep_status, "is_highlighted": sleep_is_dev},
            "steps": {"value": latest["steps"], "unit": "steps", "status": steps_status, "is_highlighted": steps_is_dev}
        },
        "baseline_status": {
            "is_established": is_established,
            "days_accumulated": days_count,
            "days_remaining": days_rem,
            "progress_percentage": progress_pct,
            "ranges": {
                "heart_rate": {"mean": baseline["avg_heart_rate"], "min": baseline["hr_min"], "max": baseline["hr_max"], "unit": "bpm"} if baseline and is_established else None,
                "resting_heart_rate": {"mean": baseline["avg_resting_hr"], "min": baseline["rhr_min"], "max": baseline["rhr_max"], "unit": "bpm"} if baseline and is_established else None,
                "sleep_duration": {"mean": baseline["avg_sleep_hours"], "min": baseline["sleep_min"], "max": baseline["sleep_max"], "unit": "hours"} if baseline and is_established else None,
                "steps": {"mean": baseline["avg_steps"], "min": baseline["steps_min"], "max": baseline["steps_max"], "unit": "steps"} if baseline and is_established else None
            }
        },
        "medical_disclaimer": settings.MEDICAL_DISCLAIMER
    }

@router.get("/trends")
def get_trends(
    period: int = Query(7, description="Number of days to display (7 or 30)"),
    current_user: dict = Depends(get_current_user)
):
    """
    Returns 7-day or 30-day trend time series for Chart.js (FR-08, US-08).
    Includes baseline bounds so normal bands can be rendered on the charts.
    """
    user_id = current_user["id"]
    valid_period = 30 if period >= 30 else 7

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT date_str, heart_rate, resting_heart_rate, sleep_duration, steps
    FROM health_metrics
    WHERE user_id = ?
    ORDER BY date_str DESC LIMIT ?
    """, (user_id, valid_period))
    rows = cursor.fetchall()

    cursor.execute("SELECT * FROM personal_baselines WHERE user_id = ?", (user_id,))
    baseline = cursor.fetchone()
    conn.close()

    # Reorder chronological (oldest to newest)
    rows = list(reversed(rows))

    labels = [r["date_str"] for r in rows]
    hr_vals = [r["heart_rate"] for r in rows]
    rhr_vals = [r["resting_heart_rate"] for r in rows]
    sleep_vals = [r["sleep_duration"] for r in rows]
    steps_vals = [r["steps"] for r in rows]

    return {
        "period_days": valid_period,
        "labels": labels,
        "metrics": {
            "heart_rate": {"values": hr_vals, "unit": "bpm"},
            "resting_heart_rate": {"values": rhr_vals, "unit": "bpm"},
            "sleep_duration": {"values": sleep_vals, "unit": "hours"},
            "steps": {"values": steps_vals, "unit": "steps"}
        },
        "baseline_bands": {
            "heart_rate": {"min": baseline["hr_min"], "max": baseline["hr_max"]} if baseline else None,
            "resting_heart_rate": {"min": baseline["rhr_min"], "max": baseline["rhr_max"]} if baseline else None,
            "sleep_duration": {"min": baseline["sleep_min"], "max": baseline["sleep_max"]} if baseline else None,
            "steps": {"min": baseline["steps_min"], "max": baseline["steps_max"]} if baseline else None
        }
    }

@router.get("/forecast")
def get_forecast(current_user: dict = Depends(get_current_user)):
    """
    Returns 7-day predictive forecast and health risk assessment (FR-11, US-11).
    Fulfills NFR-10 accuracy criterion and includes clinical advisory for high risk.
    """
    return generate_7day_forecast_and_risk(current_user["id"])
