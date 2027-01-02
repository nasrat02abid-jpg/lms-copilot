from datetime import datetime, timezone

from pydantic import ValidationError

from backend.schemas.admin import (
    AdminLogin,
    AdminResponse,
    AdminTokenResponse
)


def expect_rejection(schema, data, label):
    try:
        schema(**data)
    except ValidationError:
        print(f"{label}: PASSED")
    else:
        raise AssertionError(f"{label}: FAILED")


login = AdminLogin(
    email="ADMIN@example.com",
    password="DemoPassword123!"
)

assert login.email == "admin@example.com"
print("Valid admin login schema: PASSED")
print("Email normalization: PASSED")


expect_rejection(
    AdminLogin,
    {
        "email": "invalid-email",
        "password": "DemoPassword123!"
    },
    "Invalid email rejection"
)


expect_rejection(
    AdminLogin,
    {
        "email": "admin@example.com",
        "password": ""
    },
    "Empty password rejection"
)


expect_rejection(
    AdminLogin,
    {
        "email": "admin@example.com",
        "password": "DemoPassword123!",
        "role": "super_admin"
    },
    "Unauthorized role field rejection"
)


profile_data = {
    "id": 1,
    "full_name": "Demo Admin",
    "email": "admin@example.com",
    "role": "super_admin",
    "is_active": True,
    "created_at": datetime.now(timezone.utc),
    "password_hash": "private-test-value"
}

profile = AdminResponse(**profile_data)

assert "password_hash" not in profile.model_dump()
assert "password" not in profile.model_dump()

print("Sensitive data protection: PASSED")


expect_rejection(
    AdminResponse,
    {**profile_data, "role": "student"},
    "Invalid admin role rejection"
)


token = AdminTokenResponse(
    access_token="demo-token",
    expires_in=900
)

assert token.token_type == "bearer"
assert token.expires_in == 900

print("Admin token response schema: PASSED")

print("\nAll admin schema tests: PASSED")