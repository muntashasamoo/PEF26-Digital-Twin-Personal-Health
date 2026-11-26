"""
Automated Unit Tests for Doctor Collaboration & Administrator Portal (RBAC).
Satisfies:
- FR-12: Patient shares dashboard with doctor, revokes access; doctor views in read-only mode.
- US-12: Access verification and read-only mode enforcement.
- FR-16: Admin views and deactivates/reactivates accounts WITHOUT seeing health data.
- US-16: Account status toggle and health data redaction.
- NFR-04: Strict Role-Based Access Control.
"""
from fastapi.testclient import TestClient
from app.main import app
from app.database.crypto import create_access_token
from app.database.db import get_connection

client = TestClient(app)

def test_doctor_share_and_revoke_fr12():
    conn = get_connection()
    c = conn.cursor()
    # Ensure patient is active
    c.execute("UPDATE users SET is_active = 1, deleted_at = NULL WHERE email = 'user@digitaltwin.io'")
    c.execute("SELECT id FROM users WHERE email = 'user@digitaltwin.io'")
    patient_id = c.fetchone()["id"]
    c.execute("SELECT id FROM users WHERE email = 'doctor@hospital.org'")
    doctor_id = c.fetchone()["id"]
    conn.commit()
    conn.close()

    patient_token = create_access_token({"sub": patient_id, "role": "user"})
    doctor_token = create_access_token({"sub": doctor_id, "role": "doctor"})

    # 1. Patient shares with doctor
    share_res = client.post("/api/doctor/share", json={"doctor_email": "doctor@hospital.org"}, headers={"Authorization": f"Bearer {patient_token}"})
    assert share_res.status_code == 200
    assert share_res.json()["success"] is True

    # 2. Doctor views patient twin in read-only mode (FR-12, US-12)
    view_res = client.get(f"/api/doctor/patient/{patient_id}/twin", headers={"Authorization": f"Bearer {doctor_token}"})
    assert view_res.status_code == 200
    twin_data = view_res.json()
    assert twin_data["mode"] == "READ_ONLY"
    assert twin_data["patient"]["id"] == patient_id
    assert "baseline" in twin_data

    # 3. Patient revokes access
    revoke_res = client.post("/api/doctor/revoke", json={"doctor_email": "doctor@hospital.org"}, headers={"Authorization": f"Bearer {patient_token}"})
    assert revoke_res.status_code == 200

    # 4. Doctor subsequently denied access (US-12)
    view_denied = client.get(f"/api/doctor/patient/{patient_id}/twin", headers={"Authorization": f"Bearer {doctor_token}"})
    assert view_denied.status_code == 403
    assert "Patient has not shared their dashboard with you, or access has been revoked" in view_denied.json()["detail"]

def test_admin_portal_privacy_and_account_toggle_fr16_nfr04():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE role = 'admin'")
    admin_id = c.fetchone()["id"]
    conn.close()

    admin_token = create_access_token({"sub": admin_id, "role": "admin"})

    # 1. Admin lists users: verifies no health data is present in response (NFR-04, FR-16)
    users_res = client.get("/api/admin/users", headers={"Authorization": f"Bearer {admin_token}"})
    assert users_res.status_code == 200
    users = users_res.json()["users"]
    assert len(users) > 0
    for u in users:
        assert "heart_rate" not in u
        assert "sleep_duration" not in u
        assert "baseline" not in u
        assert "name" in u and "email" in u and "role" in u

    # 2. Admin deactivates an isolated user (FR-16, US-16)
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE email = 'deact_user@test.io'")
    c.execute("INSERT INTO users (name, email, password_hash, role, is_active, created_at) VALUES ('Deact Target', 'deact_user@test.io', 'dummy', 'user', 1, datetime('now'))")
    target_id = c.lastrowid
    conn.commit()
    conn.close()

    deact_res = client.post("/api/admin/toggle-status", json={"user_id": target_id, "is_active": False}, headers={"Authorization": f"Bearer {admin_token}"})
    assert deact_res.status_code == 200
    assert deact_res.json()["is_active"] is False

    # 3. Target user login denied while deactivated (US-16)
    login_attempt = client.post("/api/auth/login", json={"email": "deact_user@test.io", "password": "Password123!"})
    assert login_attempt.status_code == 403
    assert "deactivated" in login_attempt.json()["detail"].lower()

    # 4. Admin reactivates account
    react_res = client.post("/api/admin/toggle-status", json={"user_id": target_id, "is_active": True}, headers={"Authorization": f"Bearer {admin_token}"})
    assert react_res.status_code == 200
    assert react_res.json()["is_active"] is True
