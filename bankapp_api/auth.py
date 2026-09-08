"""JWT session tokens for BankApp.

Tokens are signed with HS256 using JWT_SECRET from the environment. The
subject is the customer's username and the role travels as a claim. The token
is delivered to browsers as an httpOnly cookie, so it is never readable by
page scripts and the frontend needs no token-handling code of its own.
"""

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from dotenv import load_dotenv
from jwt.exceptions import InvalidTokenError

env_path = Path(__file__).resolve().parent.parent / "atlas-credentials.env"
load_dotenv(env_path)

SECRET_KEY = os.getenv("JWT_SECRET")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "30"))

if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET is not set; the API cannot sign access tokens")

# The Cookie(...) parameter in main.py is named `access_token`, so the cookie
# must carry that exact name.
COOKIE_NAME = "access_token"
COOKIE_MAX_AGE = ACCESS_TOKEN_EXPIRE_MINUTES * 60

# Defaults suit local dev over http. In production the frontend and the API
# sit on different domains, which needs samesite="none" — and browsers only
# accept that together with secure=True, so set both.
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
COOKIE_SAMESITE = os.getenv("COOKIE_SAMESITE", "lax")


def create_access_token(username: str, role: str) -> str:
    """Sign a token for a customer who has just authenticated."""
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": username, "role": role, "exp": expires_at}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    """Return the token's claims, or None if it is invalid or expired.

    Returns None rather than raising so callers turn any bad token into a
    401 instead of a 500.
    """
    try:
        claims = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except InvalidTokenError:
        return None
    if not claims.get("sub"):
        return None
    return claims
