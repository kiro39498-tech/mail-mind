"""
Security utilities for token encryption and hashing.
Uses Fernet symmetric encryption for OAuth token storage.
"""

import base64
import hashlib
from cryptography.fernet import Fernet
from app.core.config import get_settings


def _get_encryption_key() -> bytes:
    """
    Derive a Fernet-compatible encryption key from SECRET_KEY.
    Fernet requires a 32-byte URL-safe base64-encoded key.
    """
    settings = get_settings()
    key_source = settings.encryption_key or settings.secret_key
    # Derive a 32-byte key using SHA-256
    key_hash = hashlib.sha256(key_source.encode()).digest()
    return base64.urlsafe_b64encode(key_hash)


def get_fernet() -> Fernet:
    """Get Fernet cipher instance."""
    return Fernet(_get_encryption_key())


def encrypt_token(token: str) -> str:
    """Encrypt a token string for secure database storage."""
    if not token:
        return ""
    fernet = get_fernet()
    return fernet.encrypt(token.encode()).decode()


def decrypt_token(encrypted_token: str) -> str:
    """Decrypt a stored token string."""
    if not encrypted_token:
        return ""
    fernet = get_fernet()
    return fernet.decrypt(encrypted_token.encode()).decode()
