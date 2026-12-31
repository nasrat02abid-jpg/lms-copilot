import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from dotenv import load_dotenv
from pwdlib import PasswordHash

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "")

if len(SECRET_KEY) < 64:
    raise RuntimeError("JWT secret is missing or too short.")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
ISSUER = "lms-copilot"
AUDIENCE = "lms-copilot-api"

password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(
    password: str,
    hashed_password: str
) -> bool:
    return password_hasher.verify(
        password,
        hashed_password
    )


def create_access_token(student_id: int) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(student_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        ),
        "iss": ISSUER,
        "aud": AUDIENCE,
        "type": "access"
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def decode_access_token(token: str) -> int | None:
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={
                "require": [
                    "sub", "iat", "exp",
                    "iss", "aud", "type"
                ]
            }
        )

        if payload.get("type") != "access":
            return None

        student_id = int(payload["sub"])

        return student_id if student_id > 0 else None

    except (jwt.InvalidTokenError, ValueError, TypeError):
        return None
