import os
import tempfile
from dataclasses import dataclass

@dataclass
class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "Digital Twin for Personal Health")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    API_PREFIX: str = "/api"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "digital-twin-super-secret-key-2026-se-project-auth-secure")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))  # 24 hours
    
    # Security & NFR-03: Salted hashes, lockout for 15 minutes after 5 failed logins
    MAX_FAILED_LOGIN_ATTEMPTS: int = 5
    ACCOUNT_LOCKOUT_MINUTES: int = 15
    
    # Security & NFR-02: AES-256 field encryption key (32 bytes)
    FIELD_ENCRYPTION_KEY: bytes = os.getenv("FIELD_ENCRYPTION_KEY", "0123456789abcdef0123456789abcdef").encode("utf-8")[:32]
    
    # Database path (uses system temp dir on read-only serverless platforms like Vercel)
    DB_PATH: str = (
        os.path.join(tempfile.gettempdir(), "digital_twin.db")
        if os.getenv("VERCEL")
        else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "digital_twin.db")
    )
    
    # Machine Learning & Baseline Rules (FR-06, FR-11)
    MIN_BASELINE_DAYS: int = 14
    SYNC_INTERVAL_MINUTES: int = 60
    MAX_SYNC_RETRIES: int = 3
    
    # Medical Disclaimer (FR-15, US-15)
    MEDICAL_DISCLAIMER: str = (
        "Medical Disclaimer: The Digital Twin for Personal Health is an AI-powered personal health analytics "
        "and decision-support tool. It does not provide medical diagnosis, treatment, or clinical advice. "
        "Always consult a qualified healthcare professional for medical concerns or significant health deviations."
    )

settings = Settings()
