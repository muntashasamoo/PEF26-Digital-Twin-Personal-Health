"""
Pytest configuration and session-level fixtures.
Ensures database is initialized and seeded before test execution.
"""
import os
import pytest
from app.config import settings
from app.database.db import init_db, seed_demo_data

@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    test_db = os.path.join(os.path.dirname(os.path.dirname(__file__)), "test_digital_twin.db")
    settings.DB_PATH = test_db
    if os.path.exists(test_db):
        try: os.remove(test_db)
        except Exception: pass

    init_db()
    seed_demo_data()
    yield

    # Clean up test database after all tests complete
    if os.path.exists(test_db):
        try: os.remove(test_db)
        except Exception: pass
