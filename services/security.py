"""Password hashing. Passwords are NEVER stored as plain text.

Uses PBKDF2-HMAC-SHA256 with a random salt per user (Python standard library).
"""
import hashlib
import hmac
import os
import re

ITERATIONS = 200_000


def hash_password(password: str, salt: str = None):
    """Return (hash_hex, salt_hex). A new random salt is made when none is given."""
    salt_bytes = bytes.fromhex(salt) if salt else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_bytes, ITERATIONS)
    return digest.hex(), salt_bytes.hex()


def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    candidate, _ = hash_password(password, salt)
    return hmac.compare_digest(candidate, stored_hash)   # constant-time comparison


def validate_password_strength(password: str) -> None:
    if len(password or "") < 8 or not re.search(r"[A-Za-z]", password) \
            or not re.search(r"[0-9]", password):
        raise ValueError("Password must be at least 8 characters and contain letters and digits.")
