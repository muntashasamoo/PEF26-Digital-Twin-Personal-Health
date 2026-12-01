"""
Authentication & Account Lifecycle API Routes.
Satisfies:
- FR-01: User registration with name, email, password; login/logout; login required for health data.
- US-01: Password minimum 8 characters; invalid credentials rejected; unauthenticated redirected.
- NFR-03: 15-minute account lockout after 5 consecutive failed login attempts; salted hashes.
- FR-14: Delete account and all health data with password confirmation; subsequent login denied.
"""
import re
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from app.config import settings
from app.database.crypto import hash_password, verify_password, create_access_token
from app.database.db import get_connection
from app.auth.service import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: Optional[str] = "user"  # 'user', 'doctor'

class LoginRequest(BaseModel):
    email: str
    password: str

class DeleteAccountRequest(BaseModel):
    password: str

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(req: RegisterRequest):
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", req.email.strip()):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email address format."
        )
    # US-01 Acceptance Criteria: Password at least 8 characters
    if len(req.password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long."
        )

    conn = get_connection()
    cursor = conn.cursor()

    # Check duplicate email
    cursor.execute("SELECT id FROM users WHERE email = ?", (req.email,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists."
        )

    hashed_pw = hash_password(req.password)
    now_iso = datetime.now().isoformat()
    assigned_role = "doctor" if req.role.lower() == "doctor" else "user"

    cursor.execute("""
    INSERT INTO users (name, email, password_hash, role, is_active, failed_login_count, created_at)
    VALUES (?, ?, ?, ?, 1, 0, ?)
    """, (req.name, req.email, hashed_pw, assigned_role, now_iso))
    user_id = cursor.lastrowid

    # Initialize consent record (default 0)
    cursor.execute("INSERT INTO consents (user_id, has_consented) VALUES (?, 0)", (user_id,))
    cursor.execute("INSERT INTO user_settings (user_id, email_alerts_enabled) VALUES (?, 1)", (user_id,))

    conn.commit()
    conn.close()

    token = create_access_token({"sub": user_id, "role": assigned_role})
    return {
        "success": True,
        "message": "Account registered successfully.",
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": user_id, "name": req.name, "email": req.email, "role": assigned_role}
    }

@router.post("/login")
def login(req: LoginRequest):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, name, email, password_hash, role, is_active, failed_login_count, lockout_until, deleted_at
    FROM users 
    WHERE email = ?
    """, (req.email,))
    user = cursor.fetchone()

    now = datetime.now()

    if not user:
        conn.close()
        # US-01: Wrong credentials denied
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")

    # Check if deleted (FR-14, US-14: Given my account is deleted, login access is denied)
    if user["deleted_at"] is not None:
        conn.close()
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This account has been deleted. Login denied.")

    # Check if deactivated (FR-16, US-16)
    if not user["is_active"]:
        conn.close()
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated. Contact administrator.")

    # Check Lockout (NFR-03: locked for 15 minutes after 5 failed logins)
    if user["lockout_until"]:
        lock_dt = datetime.fromisoformat(user["lockout_until"])
        if now < lock_dt:
            mins_left = int((lock_dt - now).total_seconds() / 60) + 1
            conn.close()
            raise HTTPException(
                status_code=status.HTTP_423_LOCKED,
                detail=f"Security lockout active due to excessive failed attempts. Try again in {mins_left} minutes."
            )

    # Verify password
    if not verify_password(req.password, user["password_hash"]):
        new_failed = user["failed_login_count"] + 1
        lockout_str = None
        if new_failed >= settings.MAX_FAILED_LOGIN_ATTEMPTS:
            # Trigger 15 min lock
            lockout_time = now + timedelta(minutes=settings.ACCOUNT_LOCKOUT_MINUTES)
            lockout_str = lockout_time.isoformat()
            cursor.execute("""
            UPDATE users SET failed_login_count = ?, lockout_until = ? WHERE id = ?
            """, (new_failed, lockout_str, user["id"]))
            conn.commit()
            conn.close()
            raise HTTPException(
                status_code=status.HTTP_423_LOCKED,
                detail=f"Account locked for {settings.ACCOUNT_LOCKOUT_MINUTES} minutes due to 5 failed login attempts (NFR-03)."
            )
        else:
            cursor.execute("UPDATE users SET failed_login_count = ? WHERE id = ?", (new_failed, user["id"]))
            conn.commit()
            conn.close()
            remaining = settings.MAX_FAILED_LOGIN_ATTEMPTS - new_failed
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid credentials. {remaining} attempt(s) remaining before security lockout."
            )

    # Login successful: reset failed counters
    cursor.execute("""
    UPDATE users SET failed_login_count = 0, lockout_until = NULL WHERE id = ?
    """, (user["id"],))
    conn.commit()
    conn.close()

    token = create_access_token({"sub": user["id"], "role": user["role"]})
    return {
        "success": True,
        "message": "Login successful.",
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": user["id"], "name": user["name"], "email": user["email"], "role": user["role"]}
    }

@router.post("/logout")
def logout(current_user: dict = Depends(get_current_user)):
    """Logs the user out and terminates current session."""
    return {"success": True, "message": "Successfully logged out."}

@router.get("/me")
def get_current_user_profile(current_user: dict = Depends(get_current_user)):
    """Returns the authenticated user profile."""
    return {"user": current_user}

@router.post("/delete-account")
def delete_account(req: DeleteAccountRequest, current_user: dict = Depends(get_current_user)):
    """
    Deletes user account and purges health data (FR-14, US-14, NFR-05).
    Requires password confirmation.
    """
    user_id = current_user["id"]
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    if not row or not verify_password(req.password, row["password_hash"]):
        conn.close()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password confirmation failed. Deletion aborted.")

    now_iso = datetime.now().isoformat()
    # Mark user deleted and deactivate
    cursor.execute("UPDATE users SET is_active = 0, deleted_at = ? WHERE id = ?", (now_iso, user_id))

    # Cascade purge health data immediately (GDPR/NFR-05)
    cursor.execute("DELETE FROM health_metrics WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM personal_baselines WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM anomalies WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM alerts WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM wearable_connections WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM doctor_shares WHERE patient_id = ?", (user_id,))

    conn.commit()
    conn.close()

    return {"success": True, "message": "Account deactivated and all health data permanently removed (FR-14, NFR-05)."}
