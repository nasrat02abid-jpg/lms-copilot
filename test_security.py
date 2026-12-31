import jwt
from datetime import datetime, timedelta, timezone

from backend.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    SECRET_KEY,
    ALGORITHM,
    ISSUER,
    AUDIENCE
)

password = "DemoPassword123!"
hashed = hash_password(password)

assert hashed != password
assert hashed.startswith("$argon2id$")
print("Password hashing: PASSED")

assert verify_password(password, hashed)
print("Correct password verification: PASSED")

assert not verify_password("WrongPassword", hashed)
print("Incorrect password rejection: PASSED")

token = create_access_token(101)
assert decode_access_token(token) == 101
print("JWT creation and verification: PASSED")

assert decode_access_token("invalid-token") is None
print("Invalid token rejection: PASSED")

now = datetime.now(timezone.utc)

expired_token = jwt.encode(
    {
        "sub": "101",
        "iat": now - timedelta(hours=1),
        "exp": now - timedelta(minutes=1),
        "iss": ISSUER,
        "aud": AUDIENCE,
        "type": "access"
    },
    SECRET_KEY,
    algorithm=ALGORITHM
)

assert decode_access_token(expired_token) is None
print("Expired token rejection: PASSED")

print("\nAll security tests: PASSED")
