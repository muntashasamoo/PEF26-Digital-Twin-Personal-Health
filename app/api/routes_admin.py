"""
System Administration API Routes.
Satisfies:
- FR-16: Administrator views and deactivates/reactivates user accounts WITHOUT seeing health data.
- US-16: Account status toggle and zero health data exposure.
- NFR-04: Strict RBAC isolation (Admin cannot access clinical metrics).
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from app.auth.service import require_admin
from app.database.db import get_connection

router = APIRouter(prefix="/admin", tags=["Administrator Management"])

class ToggleStatusRequest(BaseModel):
    user_id: int
    is_active: bool

@router.get("/users")
def list_system_users(admin: dict = Depends(require_admin)):
    """
    Administrator lists user accounts (names, emails, roles, active status).
    Strictly excludes all health measurements, metrics, baselines, and anomalies (FR-16, NFR-04).
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, name, email, role, is_active, failed_login_count, created_at, deleted_at
    FROM users
    ORDER BY id ASC
    """)
    rows = cursor.fetchall()
    conn.close()

    users_list = []
    for r in rows:
        users_list.append({
            "id": r["id"],
            "name": r["name"],
            "email": r["email"],
            "role": r["role"],
            "is_active": bool(r["is_active"]),
            "failed_login_count": r["failed_login_count"],
            "created_at": r["created_at"],
            "is_deleted": r["deleted_at"] is not None
        })

    return {
        "users": users_list,
        "total_users": len(users_list),
        "note": "Health data columns are strictly redacted from the Administrator view per NFR-04 & FR-16."
    }

@router.post("/toggle-status")
def toggle_user_account_status(req: ToggleStatusRequest, admin: dict = Depends(require_admin)):
    """Deactivates or reactivates a user account (FR-16, US-16)."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, role FROM users WHERE id = ?", (req.user_id,))
    target = cursor.fetchone()
    if not target:
        conn.close()
        raise HTTPException(status_code=404, detail="Target user not found.")

    if target["role"] == "admin":
        conn.close()
        raise HTTPException(status_code=400, detail="Cannot deactivate an administrator account.")

    cursor.execute("""
    UPDATE users SET is_active = ? WHERE id = ?
    """, (1 if req.is_active else 0, req.user_id))
    conn.commit()
    conn.close()

    status_word = "reactivated" if req.is_active else "deactivated"
    return {
        "success": True,
        "message": f"User account has been {status_word} successfully.",
        "user_id": req.user_id,
        "is_active": req.is_active
    }
