"""
Automated Unit Tests for Wearables API Connector & Sync Resilience.
Satisfies:
- FR-02: Consent required before collecting wearable data.
- FR-03: Connect and disconnect wearable account through Wearables API.
- US-03: Status shows Connected, disconnect stops future import.
- FR-04: Automatic and manual sync; retry up to 3 times on failure (NFR-08).
"""
from fastapi.testclient import TestClient
from app.main import app
from app.database.db import get_connection
from app.wearables.connector import connect_wearable_account, disconnect_wearable_account, sync_wearable_data

client = TestClient(app)

def test_consent_prerequisite_before_wearable_connect():
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE email = 'noconsent@test.io'")
    conn.commit()
    c.execute("INSERT INTO users (name, email, password_hash, role, is_active, created_at) VALUES ('No Consent', 'noconsent@test.io', 'dummy', 'user', 1, datetime('now'))")
    uid = c.lastrowid
    # Default consent = 0
    c.execute("INSERT INTO consents (user_id, has_consented) VALUES (?, 0)", (uid,))
    conn.commit()
    conn.close()

    # Attempt connect without consent
    res = connect_wearable_account(uid, "google_health")
    assert res["success"] is False
    assert "Consent required" in res["error"]

    # Grant consent
    conn = get_connection()
    conn.execute("UPDATE consents SET has_consented = 1 WHERE user_id = ?", (uid,))
    conn.commit()
    conn.close()

    # Connect wearable now succeeds
    res_ok = connect_wearable_account(uid, "google_health", "Fitbit Sense")
    assert res_ok["success"] is True
    assert res_ok["status"] == "Connected"

def test_wearable_sync_and_retry_resilience_nfr08():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE email = 'user@digitaltwin.io'")
    uid = c.fetchone()["id"]
    conn.close()

    # Normal sync
    res = sync_wearable_data(uid, days_to_sync=1, simulate_failure=False)
    assert res["success"] is True
    assert "last_sync_time" in res
    assert res["records_ingested"] >= 1

    # Simulate failure: must retry up to 3 times and record failure (NFR-08, US-04)
    res_fail = sync_wearable_data(uid, days_to_sync=1, simulate_failure=True)
    assert res_fail["success"] is False
    assert "3 retry attempts" in res_fail["error"]

    # Disconnect wearable
    disc = disconnect_wearable_account(uid)
    assert disc["status"] == "Not connected"

    # Future sync fails while disconnected
    res_disc = sync_wearable_data(uid, days_to_sync=1)
    assert res_disc["success"] is False
    assert "No wearable is currently connected" in res_disc["error"]
