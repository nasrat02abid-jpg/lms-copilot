from datetime import datetime, timedelta, timezone

import jwt

from backend.core.security import (
    create_access_token,
    decode_access_token,
    SECRET_KEY,
    ALGORITHM,
    ISSUER
)

from backend.core.admin_security import (
    create_admin_access_token,
    decode_admin_access_token,
    ADMIN_AUDIENCE,
    ADMIN_TOKEN_TYPE
)


admin_token = create_admin_access_token(1)

assert decode_admin_access_token(admin_token) == 1
print("Admin token validation: PASSED")


student_token = create_access_token(1)

assert decode_admin_access_token(student_token) is None
print("Student token rejected by admin security: PASSED")


assert decode_access_token(admin_token) is None
print("Admin token rejected by student security: PASSED")


assert decode_admin_access_token("invalid-token") is None
print("Invalid admin token rejection: PASSED")


now = datetime.now(timezone.utc)

expired_token = jwt.encode(
    {
        "sub": "1",
        "iat": now - timedelta(minutes=30),
        "exp": now - timedelta(minutes=1),
        "iss": ISSUER,
        "aud": ADMIN_AUDIENCE,
        "type": ADMIN_TOKEN_TYPE
    },
    SECRET_KEY,
    algorithm=ALGORITHM
)

assert decode_admin_access_token(expired_token) is None
print("Expired admin token rejection: PASSED")


print("\nAll admin security tests: PASSED")