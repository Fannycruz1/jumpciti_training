"""Password hashing for BankApp.

Calls the bcrypt package directly instead of going through passlib.
passlib 1.7.4 reads `bcrypt.__about__` to detect the backend version, and
bcrypt removed that attribute in 4.1 — so with the installed bcrypt 5.0.0 a
`CryptContext(schemes=["bcrypt"])` raises on every hash() and verify() call.
"""

import bcrypt

# bcrypt hashes at most 72 bytes of input and rejects anything longer.
MAX_PASSWORD_BYTES = 72


def hash_password(plain: str) -> str:
    """Hash a plaintext password for storage."""
    encoded = plain.encode("utf-8")
    if len(encoded) > MAX_PASSWORD_BYTES:
        raise ValueError(
            f"Password is longer than {MAX_PASSWORD_BYTES} bytes, which bcrypt cannot hash"
        )
    return bcrypt.hashpw(encoded, bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """Check a plaintext password against a stored bcrypt hash.

    Returns False rather than raising when `hashed` is not a usable bcrypt
    hash, so a malformed or un-migrated row fails the login instead of
    crashing the request with a 500.
    """
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except (ValueError, TypeError):
        return False