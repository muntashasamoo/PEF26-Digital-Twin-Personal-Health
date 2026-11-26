"""
Consent Management API Routes.
Satisfies:
- FR-02: The system shall ask for the user's consent before collecting health data
         and let the user withdraw consent at any time.
- US-02:
    * Given I have not consented, system prompts for consent first.
    * Given I withdraw consent, collection halts immediately.
    * Given I open settings, consent status and timestamp are displayed.
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from app.auth.service import get_current_user
from app.database.db import get_connection

router = APIRouter(prefix="/consent", tags=["Consent Management"])

@router.get("/status")
def get_consent_status(current_user: dict = Depends(get_current_user)):
    """Returns current consent status and date (US-02)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT has_consented, consent_date, withdrawn_date 
    FROM consents 
    WHERE user_id = ?
    """, (current_user["id"],))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return {
            "has_consented": False,
            "consent_date": None,
            "withdrawn_date": None,
            "status_text": "Consent Pending"
        }

    return {
        "has_consented": bool(row["has_consented"]),
        "consent_date": row["consent_date"],
        "withdrawn_date": row["withdrawn_date"],
        "status_text": "Consent Granted" if row["has_consented"] else "Consent Withdrawn"
    }

@router.post("/grant")
def grant_consent(current_user: dict = Depends(get_current_user)):
    """Grants consent for wearable health data ingestion and ML twin analysis (FR-02)."""
    now_iso = datetime.now().isoformat()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO consents (user_id, has_consented, consent_date, withdrawn_date)
    VALUES (?, 1, ?, NULL)
    ON CONFLICT(user_id) DO UPDATE SET
        has_consented = 1,
        consent_date = excluded.consent_date,
        withdrawn_date = NULL
    """, (current_user["id"], now_iso))
    conn.commit()
    conn.close()

    return {
        "success": True,
        "message": "Consent granted. Health data collection and baseline learning enabled.",
        "has_consented": True,
        "consent_date": now_iso
    }

@router.post("/withdraw")
def withdraw_consent(current_user: dict = Depends(get_current_user)):
    """Withdraws consent. Data collection stops immediately (FR-02, US-02)."""
    now_iso = datetime.now().isoformat()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE consents 
    SET has_consented = 0, withdrawn_date = ?
    WHERE user_id = ?
    """, (now_iso, current_user["id"]))

    # Also suspend active wearable sync
    cursor.execute("""
    UPDATE wearable_connections
    SET sync_status = 'SUSPENDED_NO_CONSENT'
    WHERE user_id = ?
    """, (current_user["id"],))

    conn.commit()
    conn.close()

    return {
        "success": True,
        "message": "Consent withdrawn. Automated and manual data collection stopped immediately.",
        "has_consented": False,
        "withdrawn_date": now_iso
    }
