from sqlalchemy import select

from backend.core.database import SessionLocal
from backend.models.academic import University
from backend.services.university_config import (
    get_university_config
)


def find_id(db, code):
    university = db.scalar(
        select(University).where(
            University.code == code
        )
    )
    assert university is not None
    return university.id


def expect_rejection(db, university_id, message):
    try:
        get_university_config(db, university_id)
    except ValueError as error:
        assert str(error) == message
    else:
        raise AssertionError("Expected rejection.")


with SessionLocal() as db:

    abasyn_id = find_id(db, "ABASYN-PESHAWAR")
    demo_id = find_id(db, "DEMO-UNIVERSITY-B")
    inactive_id = find_id(db, "DEMO-UNIVERSITY-C")

    abasyn = get_university_config(db, abasyn_id)
    demo = get_university_config(db, demo_id)

    assert abasyn.lms_type == "moodle"
    print("Abasyn configuration: PASSED")

    assert demo.lms_type == "moodle"
    print("Demo configuration: PASSED")

    assert abasyn.lms_url != demo.lms_url
    print("Separate LMS configuration: PASSED")

    expect_rejection(
        db, inactive_id, "University is inactive."
    )
    print("Inactive university rejection: PASSED")

    expect_rejection(
        db, -1, "University not found."
    )
    print("Unknown university rejection: PASSED")

print("\nAll configuration tests: PASSED")
