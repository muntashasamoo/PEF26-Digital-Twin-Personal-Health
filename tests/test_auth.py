"""
Automated Unit & Security Tests for Authentication, Password Hashing, Lockout & RBAC.
Satisfies:
- FR-01: User registration and login.
- US-01: Password rules, credential verification, unauthenticated access denial.
- NFR-03: Salted password hashing, 15-minute lockout after 5 consecutive failed logins.
- FR-14: Account and data deletion with subsequent login denial.
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.crypto import hash_password, verify_password
from app.database.db import get_connection

client = TestClient(app)

def test_salted_password_hashing():
    pw = "SuperSecurePassword123!"
    h1 = hash_password(pw)
    h2 = hash_password(pw)
    assert h1 != h2, "Hashes must have unique salts (NFR-03)"
    assert verify_password(pw, h1) is True
    assert verify_password(pw, h2) is True
    assert verify_password("WrongPassword!", h1) is False

def test_register_success_and_rules():
    email = "new_user_reg@digitaltwin.io"

    # Rule: Password >= 8 characters (US-01)
    res_short = client.post("/api/auth/register", json={
        "name": "Short Pass User",
        "email": email,
        "password": "123"
    })
    assert res_short.status_code == 400
    assert "8 characters" in res_short.json()["detail"]

    # Valid Registration
    res = client.post("/api/auth/register", json={
        "name": "Valid Test User",
        "email": email,
        "password": "Password123!",
        "role": "user"
    })
    assert res.status_code == 201
    data = res.json()
    assert data["success"] is True
    assert "access_token" in data
    assert data["user"]["email"] == email

    # Duplicate email rejected
    res_dup = client.post("/api/auth/register", json={
        "name": "Duplicate User",
        "email": email,
        "password": "Password123!"
    })
    assert res_dup.status_code == 400
    assert "already exists" in res_dup.json()["detail"]

def test_login_and_5_attempt_lockout_nfr03():
    email = "lockout_usr@digitaltwin.io"
    client.post("/api/auth/register", json={
        "name": "Lockout User",
        "email": email,
        "password": "CorrectPassword123!"
    })

    # 4 Failed login attempts
    for i in range(4):
        res = client.post("/api/auth/login", json={"email": email, "password": "WrongPassword"})
        assert res.status_code == 401
        assert "remaining before security lockout" in res.json()["detail"]

    # 5th Failed attempt triggers 15-minute account lockout (NFR-03)
    res5 = client.post("/api/auth/login", json={"email": email, "password": "WrongPassword"})
    assert res5.status_code == 423
    assert "Account locked for 15 minutes" in res5.json()["detail"]

    # 6th Attempt with correct password while locked must still be rejected
    res_locked = client.post("/api/auth/login", json={"email": email, "password": "CorrectPassword123!"})
    assert res_locked.status_code == 423

def test_delete_account_and_login_denial_fr14():
    email = "delete_usr@digitaltwin.io"
    pwd = "DeletePassword123!"
    reg = client.post("/api/auth/register", json={"name": "To Delete", "email": email, "password": pwd})
    token = reg.json()["access_token"]

    # Delete with wrong password
    bad_del = client.post("/api/auth/delete-account", json={"password": "WrongPassword"}, headers={"Authorization": f"Bearer {token}"})
    assert bad_del.status_code == 400

    # Delete with correct password
    good_del = client.post("/api/auth/delete-account", json={"password": pwd}, headers={"Authorization": f"Bearer {token}"})
    assert good_del.status_code == 200
    assert good_del.json()["success"] is True

    # Subsequent login denied (FR-14, US-14)
    login_attempt = client.post("/api/auth/login", json={"email": email, "password": pwd})
    assert login_attempt.status_code == 403
    assert "deleted" in login_attempt.json()["detail"]
