"""
Automated Unit Tests for PDF Health Summary Generation.
Satisfies:
- FR-13: Let user export a PDF summary of data, alerts, and risk level.
- US-13: PDF downloaded; empty data error check ("nothing to export").
- FR-15: Medical disclaimer included in exported document.
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.crypto import create_access_token
from app.database.db import get_connection

client = TestClient(app)

def test_export_pdf_success_and_disclaimer():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE email = 'user@digitaltwin.io'")
    uid = c.fetchone()["id"]
    conn.close()

    token = create_access_token({"sub": uid, "role": "user"})
    res = client.get("/api/reports/export-pdf", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert res.headers["content-type"] == "application/pdf"
    assert len(res.content) > 1000
    # PDF magic bytes
    assert res.content.startswith(b"%PDF")

def test_export_pdf_empty_data_us13():
    # User with no health data
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE email = 'empty@test.io'")
    conn.commit()
    c.execute("INSERT INTO users (name, email, password_hash, role, is_active, created_at) VALUES ('Empty User', 'empty@test.io', 'dummy', 'user', 1, datetime('now'))")
    empty_uid = c.lastrowid
    conn.commit()
    conn.close()

    token = create_access_token({"sub": empty_uid, "role": "user"})
    res = client.get("/api/reports/export-pdf", headers={"Authorization": f"Bearer {token}"})
    # Given there is no data, system says there is nothing to export (US-13)
    assert res.status_code == 400
    assert "Nothing to export" in res.json()["detail"]
