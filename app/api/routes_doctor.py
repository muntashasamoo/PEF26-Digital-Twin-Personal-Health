"""
Doctor Collaboration & Shared Dashboard API Routes.
Satisfies:
- FR-12: Patient shares dashboard with doctor, revokes access, and doctor views in read-only mode.
- US-12: Doctor read-only restrictions and access verification.
- NFR-04: Role-based access control (Doctor sees only shared patient data).
"""
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from app.auth.service import get_current_user, require_doctor
from app.config import settings
from app.database.db import get_connection

router = APIRouter(prefix="/doctor", tags=["Doctor Collaboration"])

class ShareDoctorRequest(BaseModel):
    doctor_email: EmailStr

class RevokeDoctorRequest(BaseModel):
    doctor_email: EmailStr

@router.post("/share")
def share_dashboard_with_doctor(req: ShareDoctorRequest, current_user: dict = Depends(get_current_user)):
    """Patient shares their digital twin dashboard with a doctor's registered email (FR-12, US-12)."""
    patient_id = current_user["id"]
    now_iso = datetime.now().isoformat()

    conn = get_connection()
    cursor = conn.cursor()

    # Check if doctor email exists in the system
    cursor.execute("SELECT id, role FROM users WHERE email = ?", (req.doctor_email,))
    doc_row = cursor.fetchone()
    if not doc_row or doc_row["role"] != "doctor":
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No registered healthcare professional found with this email address. Please ensure your doctor has registered an account."
        )

    # Insert or activate share
    cursor.execute("""
    INSERT INTO doctor_shares (patient_id, doctor_email, is_active, created_at, revoked_at)
    VALUES (?, ?, 1, ?, NULL)
    """, (patient_id, req.doctor_email, now_iso))

    conn.commit()
    conn.close()

    return {
        "success": True,
        "message": f"Digital Twin access shared with Dr. {req.doctor_email} in read-only mode.",
        "doctor_email": req.doctor_email
    }

@router.post("/revoke")
def revoke_doctor_access(req: RevokeDoctorRequest, current_user: dict = Depends(get_current_user)):
    """Patient revokes doctor's access to their digital twin (FR-12, US-12)."""
    patient_id = current_user["id"]
    now_iso = datetime.now().isoformat()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE doctor_shares 
    SET is_active = 0, revoked_at = ?
    WHERE patient_id = ? AND doctor_email = ? AND is_active = 1
    """, (now_iso, patient_id, req.doctor_email))

    affected = cursor.rowcount
    conn.commit()
    conn.close()

    if affected == 0:
        raise HTTPException(status_code=404, detail="No active share found for this doctor email.")

    return {
        "success": True,
        "message": f"Access for {req.doctor_email} has been revoked immediately."
    }

@router.get("/my-shares")
def get_patient_active_shares(current_user: dict = Depends(get_current_user)):
    """Patient views which doctors currently have access to their dashboard."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, doctor_email, is_active, created_at, revoked_at
    FROM doctor_shares
    WHERE patient_id = ?
    ORDER BY created_at DESC
    """, (current_user["id"],))
    rows = cursor.fetchall()
    conn.close()

    return {"shares": [dict(r) for r in rows]}

# ----------------- Doctor Specific Endpoints ----------------- #

@router.get("/patients")
def list_shared_patients(doctor: dict = Depends(require_doctor)):
    """Doctor lists all patients who have granted active read-only sharing (NFR-04)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT ds.id as share_id, ds.patient_id, u.name as patient_name, u.email as patient_email,
           ds.created_at as shared_since, pb.is_established, pb.days_accumulated
    FROM doctor_shares ds
    JOIN users u ON ds.patient_id = u.id
    LEFT JOIN personal_baselines pb ON ds.patient_id = pb.user_id
    WHERE ds.doctor_email = ? AND ds.is_active = 1 AND u.deleted_at IS NULL
    """, (doctor["email"],))
    patients = cursor.fetchall()
    conn.close()

    return {"shared_patients": [dict(p) for p in patients]}

@router.get("/patient/{patient_id}/twin")
def view_patient_twin_read_only(patient_id: int, doctor: dict = Depends(require_doctor)):
    """
    Doctor views patient's complete digital twin in READ-ONLY mode (FR-12, US-12, NFR-04).
    Enforces active share verification before returning telemetry.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Verify active share
    cursor.execute("""
    SELECT id FROM doctor_shares 
    WHERE patient_id = ? AND doctor_email = ? AND is_active = 1
    """, (patient_id, doctor["email"]))
    share = cursor.fetchone()

    if not share and doctor.get("role") != "admin":
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Patient has not shared their dashboard with you, or access has been revoked (US-12)."
        )

    # Fetch patient info & baseline
    cursor.execute("SELECT id, name, email FROM users WHERE id = ?", (patient_id,))
    patient = cursor.fetchone()

    cursor.execute("SELECT * FROM personal_baselines WHERE user_id = ?", (patient_id,))
    baseline = cursor.fetchone()

    cursor.execute("""
    SELECT date_str, heart_rate, resting_heart_rate, sleep_duration, steps
    FROM health_metrics WHERE user_id = ?
    ORDER BY date_str DESC LIMIT 30
    """, (patient_id,))
    metrics = cursor.fetchall()

    cursor.execute("""
    SELECT metric_name, observed_value, expected_range, severity, timestamp
    FROM anomalies WHERE user_id = ?
    ORDER BY timestamp DESC LIMIT 5
    """, (patient_id,))
    anomalies = cursor.fetchall()

    conn.close()

    from app.ml_models.forecaster import generate_7day_forecast_and_risk
    forecast = generate_7day_forecast_and_risk(patient_id)

    return {
        "mode": "READ_ONLY",
        "doctor_viewer": doctor["email"],
        "patient": dict(patient),
        "baseline": dict(baseline) if baseline else None,
        "recent_metrics": [dict(m) for m in metrics],
        "recent_anomalies": [dict(a) for a in anomalies],
        "forecast": forecast,
        "medical_disclaimer": settings.MEDICAL_DISCLAIMER
    }
