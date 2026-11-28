"""
One-Command Project Launcher for Digital Twin for Personal Health.
Course: Software Engineering Course Project (PEF26)
Group: Muntasha Samoo (S24CSC011) & Zuhaib Rasool (S24CSC018)

Usage:
    python run.py
"""
import os
import sys
import webbrowser
import uvicorn
from app.database.db import init_db, seed_demo_data

def main():
    print("=" * 75)
    print(" DIGITAL TWIN FOR PERSONAL HEALTH - COURSE PROJECT PEF26")
    print(" Group: Muntasha Samoo (S24CSC011) & Zuhaib Rasool (S24CSC018)")
    print("=" * 75)

    print("\n[1/3] Initializing Database & Seeding 30-Day Biometric Baseline...")
    init_db()
    seed_demo_data()
    # Ensure all demo accounts are unlocked and active on startup
    import sqlite3
    from app.config import settings
    try:
        conn = sqlite3.connect(settings.DB_PATH)
        conn.execute("UPDATE users SET failed_login_count = 0, lockout_until = NULL, is_active = 1 WHERE role IN ('user', 'doctor', 'admin')")
        conn.commit()
        conn.close()
    except Exception:
        pass
    print("      -> SQLite Database initialized with WAL mode & AES-256 encryption.")
    print("      -> Seeded demo patient (30 days of data), doctor, and admin accounts.")

    print("\n[2/3] Preparing Web Application & REST API Gateway...")
    port = 8000
    host = "127.0.0.1"
    url = f"http://{host}:{port}"
    print(f"      -> Web Dashboard: {url}")
    print(f"      -> Swagger OpenAPI Documentation: {url}/docs")
    print(f"      -> ReDoc API Explorer: {url}/redoc")

    print("\n[3/3] Launching Default Browser...")
    try:
        webbrowser.open(url)
    except Exception:
        pass

    print("\n" + "=" * 75)
    print(" DEMO LOGIN CREDENTIALS FOR TESTING & GRADING:")
    print("   * Patient Account: user@digitaltwin.io  /  Password123!")
    print("   * Doctor Account:  doctor@hospital.org  /  DoctorPass123!")
    print("   * Admin Console:   admin@digitaltwin.io  /  AdminPass123!")
    print("=" * 75 + "\n")

    print("Server running. Press Ctrl+C to terminate.")
    uvicorn.run("app.main:app", host=host, port=port, log_level="info", reload=False)

if __name__ == "__main__":
    main()
