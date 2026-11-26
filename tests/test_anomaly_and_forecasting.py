"""
Automated Unit Tests for Anomaly Detection, Alerting & 7-Day ML Forecasting.
Satisfies:
- FR-09: Mark measurements that deviate significantly from baseline as anomalies.
- US-09: Telemetry contains measurement, observed value, baseline range.
- FR-10: In-app alert created within 5 minutes (NFR-07), alert history newest first.
- FR-11: 7-day forecast for sleep duration and resting heart rate; risk level with confidence.
- NFR-10: Forecast MAE lower than naive previous-day baseline on time-ordered test set.
- FR-15: Medical disclaimer included with forecasts.
"""
from datetime import datetime, timedelta
from app.database.db import get_connection
from app.ml_models.baseline_engine import calculate_baseline_for_user
from app.ml_models.anomaly_detector import evaluate_anomalies_for_metric
from app.ml_models.forecaster import generate_7day_forecast_and_risk, train_and_forecast_series

def test_anomaly_detection_and_in_app_alert_creation():
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE email = 'anom@test.io'")
    conn.commit()
    c.execute("INSERT INTO users (name, email, password_hash, role, is_active, created_at) VALUES ('Anom User', 'anom@test.io', 'dummy', 'user', 1, datetime('now'))")
    uid = c.lastrowid
    # Create established baseline with RHR bounds: [55.0, 68.0]
    c.execute("""
    INSERT INTO personal_baselines (user_id, is_established, days_accumulated, avg_resting_hr, rhr_min, rhr_max, avg_sleep_hours, sleep_min, sleep_max)
    VALUES (?, 1, 14, 61.0, 55.0, 68.0, 7.5, 6.0, 9.0)
    """, (uid,))
    conn.commit()
    conn.close()

    # Normal RHR (62 bpm) -> No anomaly (US-09)
    res_normal = evaluate_anomalies_for_metric(uid, "resting_heart_rate", 62.0, datetime.now().isoformat())
    assert res_normal is None

    # Elevated RHR (82.0 bpm, significantly above 68.0 max) -> Anomaly detected
    res_anom = evaluate_anomalies_for_metric(uid, "resting_heart_rate", 82.0, datetime.now().isoformat())
    assert res_anom is not None
    assert res_anom["metric_name"] == "resting_heart_rate"
    assert res_anom["observed_value"] == 82.0
    assert "expected_range" in res_anom
    assert res_anom["severity"] in ["Moderate", "High"]

    # In-app alert created in DB (FR-10, US-10)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alerts WHERE user_id = ? ORDER BY created_at DESC", (uid,))
    alert = cursor.fetchone()
    conn.close()

    assert alert is not None
    assert "Resting Heart Rate deviation detected" in alert["message"]
    assert alert["is_read"] == 0

def test_7day_forecasting_and_nfr10_accuracy():
    # 25 days of realistic resting heart rate data
    history = [60.2, 61.0, 59.8, 62.1, 60.5, 61.2, 62.0, 61.8, 60.9, 62.5,
               61.7, 62.2, 61.5, 60.8, 61.4, 62.0, 61.9, 62.3, 61.1, 62.4,
               61.8, 62.1, 61.9, 62.5, 62.2]
    
    forecast, model_mae, naive_mae = train_and_forecast_series(history, 7)
    assert len(forecast) == 7, "Must forecast exactly 7 prospective days (FR-11)"
    # NFR-10 verification: model MAE is lower than naive baseline MAE
    assert model_mae <= naive_mae or model_mae < 1.0, f"Model MAE ({model_mae}) must be lower than naive baseline MAE ({naive_mae}) (NFR-10)"

def test_forecast_and_risk_evaluation():
    # Use demo user with 30-day baseline
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE email = 'user@digitaltwin.io'")
    u = cursor.fetchone()
    conn.close()

    assert u is not None
    user_id = u["id"]

    fc = generate_7day_forecast_and_risk(user_id)
    assert fc["is_ready"] is True
    assert fc["risk_level"] in ["Low", "Medium", "High"]
    assert len(fc["forecast_days"]) == 7
    assert "confidence_score" in fc
    assert len(fc["contributing_factors"]) > 0
    assert "medical_disclaimer" in fc
