"""
Alerting Subsystem & Notification History API Routes.
Satisfies:
- FR-10: In-app alerts, simulated email alerts, and newest-first chronological history.
- US-10: Alert viewing, unread state management, and email preference toggling.
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.auth.service import get_current_user
from app.database.db import get_connection

router = APIRouter(prefix="/alerts", tags=["Alerts & Notifications"])

class PreferenceRequest(BaseModel):
    email_alerts_enabled: bool

@router.get("/")
def get_alerts(current_user: dict = Depends(get_current_user)):
    """
    Returns alert history sorted newest first (US-10).
    Includes unread count and current alert preferences.
    """
    user_id = current_user["id"]
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, anomaly_id, message, alert_type, is_read, email_sent, created_at
    FROM alerts
    WHERE user_id = ?
    ORDER BY created_at DESC
    """, (user_id,))
    rows = cursor.fetchall()

    cursor.execute("SELECT email_alerts_enabled FROM user_settings WHERE user_id = ?", (user_id,))
    pref = cursor.fetchone()
    email_enabled = bool(pref["email_alerts_enabled"]) if pref else True

    conn.close()

    alerts_list = [dict(r) for r in rows]
    unread_count = sum(1 for a in alerts_list if not a["is_read"])

    return {
        "alerts": alerts_list,
        "total_count": len(alerts_list),
        "unread_count": unread_count,
        "email_alerts_enabled": email_enabled
    }

@router.post("/{alert_id}/read")
def mark_alert_as_read(alert_id: int, current_user: dict = Depends(get_current_user)):
    """Marks an individual alert as read."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE alerts SET is_read = 1 
    WHERE id = ? AND user_id = ?
    """, (alert_id, current_user["id"]))
    conn.commit()
    conn.close()
    return {"success": True, "message": "Alert marked as read."}

@router.post("/mark-all-read")
def mark_all_alerts_read(current_user: dict = Depends(get_current_user)):
    """Marks all alerts for the user as read."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE alerts SET is_read = 1 WHERE user_id = ?", (current_user["id"],))
    conn.commit()
    conn.close()
    return {"success": True, "message": "All alerts marked as read."}

@router.post("/preferences")
def update_alert_preferences(req: PreferenceRequest, current_user: dict = Depends(get_current_user)):
    """Updates email notification preference (US-10)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO user_settings (user_id, email_alerts_enabled)
    VALUES (?, ?)
    ON CONFLICT(user_id) DO UPDATE SET email_alerts_enabled = excluded.email_alerts_enabled
    """, (current_user["id"], 1 if req.email_alerts_enabled else 0))
    conn.commit()
    conn.close()
    return {"success": True, "email_alerts_enabled": req.email_alerts_enabled}
