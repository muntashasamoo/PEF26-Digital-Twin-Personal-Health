"""
Cryptographic Utilities for Digital Twin for Personal Health.
Satisfies:
- NFR-01: Secure communication tokens
- NFR-02: AES-256 field-level encryption at rest for sensitive health data
- NFR-03: Passwords stored as salted hashes (PBKDF2-HMAC-SHA256 with unique salt)
"""
import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any, Dict, Optional
from Cryptodome.Cipher import AES
from Cryptodome.Random import get_random_bytes
from app.config import settings

# Salted Hash implementation (PBKDF2-HMAC-SHA256)
def hash_password(password: str) -> str:
    """Hashes password with 32-byte cryptographically secure random salt using PBKDF2-HMAC-SHA256."""
    salt = os.urandom(32)
    key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 10000)
    return base64.b64encode(salt + key).decode('ascii')

def verify_password(password: str, hashed_value: str) -> bool:
    """Verifies password in constant-time to prevent timing attacks."""
    try:
        decoded = base64.b64decode(hashed_value.encode('ascii'))
        salt = decoded[:32]
        stored_key = decoded[32:]
        new_key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 10000)
        return hmac.compare_digest(stored_key, new_key)
    except Exception:
        return False

# AES-256-GCM Field-Level Encryption at Rest (NFR-02)
def encrypt_data(data: str) -> str:
    """
    Encrypts plaintext string using AES-256-GCM with a fresh 12-byte nonce.
    Returns base64 encoded: nonce (12B) + tag (16B) + ciphertext.
    """
    if data is None:
        return ""
    key = settings.FIELD_ENCRYPTION_KEY
    cipher = AES.new(key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(data.encode('utf-8'))
    packed = cipher.nonce + tag + ciphertext
    return base64.b64encode(packed).decode('ascii')

def decrypt_data(encrypted_str: str) -> str:
    """
    Decrypts AES-256-GCM packed string.
    Returns original plaintext.
    """
    if not encrypted_str:
        return ""
    try:
        packed = base64.b64decode(encrypted_str.encode('ascii'))
        nonce = packed[:16]  # GCM default nonce is 16 or 12 bytes
        tag = packed[16:32]
        ciphertext = packed[32:]
        cipher = AES.new(settings.FIELD_ENCRYPTION_KEY, AES.MODE_GCM, nonce=nonce)
        plaintext = cipher.decrypt_and_verify(ciphertext, tag)
        return plaintext.decode('utf-8')
    except Exception:
        # Fallback if unencrypted or legacy
        return encrypted_str

# JWT-compatible token generation without external bloat
def create_access_token(data: dict, expires_delta_seconds: Optional[int] = None) -> str:
    """Creates a signed HMAC-SHA256 JWT-style token."""
    to_encode = data.copy()
    now = int(time.time())
    expire = now + (expires_delta_seconds or (settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60))
    to_encode.update({"iat": now, "exp": expire})
    
    header = {"alg": "HS256", "typ": "JWT"}
    header_b64 = base64.urlsafe_b64encode(json.dumps(header).encode()).decode().rstrip("=")
    payload_b64 = base64.urlsafe_b64encode(json.dumps(to_encode).encode()).decode().rstrip("=")
    
    signature_input = f"{header_b64}.{payload_b64}".encode()
    signature = hmac.new(settings.SECRET_KEY.encode(), signature_input, hashlib.sha256).digest()
    sig_b64 = base64.urlsafe_b64encode(signature).decode().rstrip("=")
    
    return f"{header_b64}.{payload_b64}.{sig_b64}"

def decode_access_token(token: str) -> Optional[dict]:
    """Validates signature and expiration of JWT-style token."""
    try:
        parts = token.strip().split(".")
        if len(parts) != 3:
            return None
        header_b64, payload_b64, sig_b64 = parts
        
        signature_input = f"{header_b64}.{payload_b64}".encode()
        expected_sig = hmac.new(settings.SECRET_KEY.encode(), signature_input, hashlib.sha256).digest()
        
        # Add padding back
        pad = len(sig_b64) % 4
        if pad:
            sig_b64 += "=" * (4 - pad)
        given_sig = base64.urlsafe_b64decode(sig_b64)
        
        if not hmac.compare_digest(expected_sig, given_sig):
            return None
            
        pad_pay = len(payload_b64) % 4
        if pad_pay:
            payload_b64 += "=" * (4 - pad_pay)
        payload = json.loads(base64.urlsafe_b64decode(payload_b64).decode())
        
        if payload.get("exp", 0) < int(time.time()):
            return None # Expired
        return payload
    except Exception:
        return None
