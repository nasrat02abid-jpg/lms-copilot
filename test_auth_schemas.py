from pydantic import ValidationError

from backend.schemas.auth import (
    StudentRegister,
    StudentLogin,
    StudentResponse
)

valid_data = {
    "full_name": "Demo Student",
    "email": "STUDENT@example.com",
    "password": "DemoPassword123!",
    "university_id": 1,
    "preferred_language": "ps"
}

student = StudentRegister(**valid_data)

assert student.email == "student@example.com"
print("Valid registration: PASSED")

invalid_cases = [
    ("Invalid email", {"email": "invalid-email"}),
    ("Short password", {"password": "123"}),
    ("Invalid university", {"university_id": 0}),
    ("Invalid language", {"preferred_language": "xyz"}),
    ("Empty name", {"full_name": "   "}),
    ("Unauthorized field", {"is_active": True})
]

for label, changes in invalid_cases:
    try:
        StudentRegister(**{**valid_data, **changes})
    except ValidationError:
        print(f"{label} rejection: PASSED")
    else:
        raise AssertionError(f"{label} was accepted")

login = StudentLogin(
    email="STUDENT@example.com",
    password="DemoPassword123!"
)

assert login.email == "student@example.com"
print("Login schema: PASSED")

assert "password" not in StudentResponse.model_fields
assert "password_hash" not in StudentResponse.model_fields
print("Password response protection: PASSED")

print("\nAll schema tests: PASSED")
