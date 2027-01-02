from pydantic import ValidationError

from backend.schemas.admin_university import (
    UniversityCreate,
    UniversityUpdate,
    UniversityStatusUpdate
)


valid_data = {
    "name": "Demo Test University",
    "code": "demo-test",
    "lms_url": "https://lms.example.com/",
    "lms_type": "moodle"
}


def expect_rejection(data, label):

    try:
        UniversityCreate(**data)

    except ValidationError:
        print(f"{label}: PASSED")

    else:
        raise AssertionError(f"{label}: FAILED")


university = UniversityCreate(**valid_data)

assert university.code == "DEMO-TEST"
assert university.lms_url == "https://lms.example.com"
assert university.is_active is False

print("Valid university creation: PASSED")
print("University code normalization: PASSED")
print("LMS URL normalization: PASSED")
print("Inactive by default: PASSED")


expect_rejection(
    {**valid_data, "lms_type": "unknown"},
    "Unsupported LMS rejection"
)

expect_rejection(
    {**valid_data, "lms_url": "http://example.com"},
    "Insecure HTTP rejection"
)

expect_rejection(
    {
        **valid_data,
        "lms_url": "https://user:password@example.com"
    },
    "URL credentials rejection"
)

expect_rejection(
    {**valid_data, "code": "invalid code"},
    "Invalid university code rejection"
)

expect_rejection(
    {**valid_data, "id": 100},
    "Unauthorized field rejection"
)


update = UniversityUpdate(
    name="Updated University"
)

assert update.model_dump(exclude_unset=True) == {
    "name": "Updated University"
}

print("Partial university update: PASSED")


status = UniversityStatusUpdate(
    is_active=True
)

assert status.is_active is True

print("University status update: PASSED")

print("\nAll university management schema tests: PASSED")