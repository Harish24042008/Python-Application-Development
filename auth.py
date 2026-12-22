"""Password hashing and bearer-token authentication."""
import hashlib
import secrets
import sqlite3

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .database import get_db

bearer = HTTPBearer(auto_error=False)


def hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600_000).hex()


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def current_user(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: sqlite3.Connection = Depends(get_db),
) -> int:
    row = None
    if cred:
        row = db.execute("SELECT id FROM users WHERE token_hash = ?",
                         (hash_token(cred.credentials),)).fetchone()
    if row is None:
        raise HTTPException(401, "Invalid or missing token", {"WWW-Authenticate": "Bearer"})
    return row["id"]
