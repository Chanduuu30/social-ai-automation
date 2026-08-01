"""
Security & Cryptographic Token Module.

Provides direct bcrypt password hashing, verification, and JWT access/refresh token generation.
"""

from datetime import datetime, timedelta, timezone
from typing import Any
import uuid
import bcrypt
from jose import JWTError, jwt

from backend.src.config.settings import get_settings


def hash_password(password: str) -> str:
    """Hashes a plain-text password using bcrypt (truncating at 72 bytes per bcrypt spec)."""
    pwd_bytes = password.encode("utf-8")
    if len(pwd_bytes) > 72:
        pwd_bytes = pwd_bytes[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain-text password against a hashed bcrypt hash."""
    pwd_bytes = plain_password.encode("utf-8")
    if len(pwd_bytes) > 72:
        pwd_bytes = pwd_bytes[:72]
    try:
        return bcrypt.checkpw(pwd_bytes, hashed_password.encode("utf-8"))
    except Exception:
        return False


def create_access_token(subject: str | uuid.UUID, expires_delta: timedelta | None = None) -> str:
    """Generates a signed JWT Access Token with short/medium expiration."""
    settings = get_settings()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.security.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode: dict[str, Any] = {
        "sub": str(subject),
        "exp": expire,
        "type": "access",
        "iat": datetime.now(timezone.utc),
    }

    secret_key = settings.security.SECRET_KEY.get_secret_value()
    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=settings.security.ALGORITHM)
    return encoded_jwt


def create_refresh_token(subject: str | uuid.UUID, expires_delta: timedelta | None = None) -> str:
    """Generates a signed JWT Refresh Token with long expiration (30 days default)."""
    settings = get_settings()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(days=30)

    to_encode: dict[str, Any] = {
        "sub": str(subject),
        "exp": expire,
        "type": "refresh",
        "iat": datetime.now(timezone.utc),
    }

    secret_key = settings.security.SECRET_KEY.get_secret_value()
    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=settings.security.ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> dict[str, Any] | None:
    """Decodes and validates a JWT token signature and expiration.

    Returns:
        Payload dictionary if valid, None if decoding or validation fails.
    """
    settings = get_settings()
    try:
        secret_key = settings.security.SECRET_KEY.get_secret_value()
        payload = jwt.decode(token, secret_key, algorithms=[settings.security.ALGORITHM])
        return payload
    except JWTError:
        return None
