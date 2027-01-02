from datetime import datetime, timedelta, timezone

import jwt

from backend.core.security import (
    SECRET_KEY,
    ALGORITHM,
    ISSUER
)


ADMIN_AUDIENCE = "lms-copilot-admin-api"
ADMIN_TOKEN_TYPE = "admin_access"
ADMIN_TOKEN_EXPIRE_MINUTES = 15


def create_admin_access_token(admin_id: int) -> str:

    if admin_id <= 0:
        raise ValueError("Invalid admin ID.")

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(admin_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=ADMIN_TOKEN_EXPIRE_MINUTES
        ),
        "iss": ISSUER,
        "aud": ADMIN_AUDIENCE,
        "type": ADMIN_TOKEN_TYPE
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def decode_admin_access_token(token: str) -> int | None:

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            audience=ADMIN_AUDIENCE,
            options={
                "require": [
                    "sub", "iat", "exp",
                    "iss", "aud", "type"
                ]
            }
        )

        if payload.get("type") != ADMIN_TOKEN_TYPE:
            return None

        admin_id = int(payload["sub"])

        return admin_id if admin_id > 0 else None

    except (
        jwt.InvalidTokenError,
        ValueError,
        TypeError
    ):
        return None