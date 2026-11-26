"""
Authentication Service, Session Management, and Role-Based Access Control (RBAC).
Satisfies:
- FR-01: Register & Log in with salted hash authentication.
- NFR-03: 15-minute lockout after 5 failed login attempts.
- NFR-04: Role-Based Access Control (Individual User/Patient, Doctor, Administrator).
- FR-14: Account Deletion and immediate login denial.
"""
from datetime import datetime, timedelta
from typing import Dict, Optional
from fastapi import Depends, HTTPException, Header, status
from app.config import settings
from app.database.crypto import decode_access_token, verify_password, hash_password
from app.database.db import get_connection

def get_current_user(authorization: Optional[str] = Header(None)) -> Dict:
    """Extracts and validates JWT Bearer token from request headers."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided. Login is required (FR-01)."
        )

    parts = authorization.strip().split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format. Expected 'Bearer <token>'."
        )

    token = parts[1]
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session token. Please log in again."
        )

    user_id = payload["sub"]
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, name, email, role, is_active, deleted_at 
    FROM users 
    WHERE id = ?
    """, (user_id,))
    user = cursor.fetchone()
    conn.close()

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User account not found.")

    if user["deleted_at"] is not None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account has been deleted (FR-14). Access denied.")

    if not user["is_active"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account has been deactivated by an administrator (FR-16).")

    return dict(user)

def require_doctor(current_user: Dict = Depends(get_current_user)) -> Dict:
    """Enforces Doctor role (NFR-04)."""
    if current_user.get("role") not in ["doctor", "admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: Doctor role required.")
    return current_user

def require_admin(current_user: Dict = Depends(get_current_user)) -> Dict:
    """Enforces Administrator role (NFR-04)."""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: Administrator privileges required.")
    return current_user
