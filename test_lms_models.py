from datetime import datetime, timezone

from pydantic import ValidationError

from backend.integrations.models import (
    LMSCourse,
    LMSAssignment,
    LMSQuiz,
    LMSSnapshot
)


course = LMSCourse(
    external_id="101",
    course_name="Introduction to Data Science",
    course_code="CS337"
)

assert course.external_id == "101"
print("Course model: PASSED")


assignment = LMSAssignment(
    external_id="201",
    course_id="101",
    title="NumPy Assignment",
    due_date=datetime.now(timezone.utc),
    status="pending"
)

assert assignment.activity_type == "assignment"
print("Assignment model: PASSED")


quiz = LMSQuiz(
    external_id="301",
    course_id="101",
    title="Data Science Quiz",
    time_limit_minutes=30,
    attempts_allowed=2
)

assert quiz.activity_type == "quiz"
assert quiz.time_limit_minutes == 30
print("Quiz model: PASSED")


snapshot = LMSSnapshot(
    university_id=1,
    synced_at=datetime.now(timezone.utc),
    courses=[course],
    assignments=[assignment],
    quizzes=[quiz]
)

assert len(snapshot.courses) == 1
assert len(snapshot.assignments) == 1
assert len(snapshot.quizzes) == 1

print("Academic snapshot: PASSED")


def expect_invalid(label, action):
    try:
        action()
    except ValidationError:
        print(f"{label}: PASSED")
    else:
        raise AssertionError(f"{label}: FAILED")


expect_invalid(
    "Empty course ID rejection",
    lambda: LMSCourse(
        external_id="",
        course_name="Test Course"
    )
)

expect_invalid(
    "Invalid activity status rejection",
    lambda: LMSAssignment(
        external_id="202",
        course_id="101",
        title="Test Assignment",
        status="invalid"
    )
)

expect_invalid(
    "Invalid quiz duration rejection",
    lambda: LMSQuiz(
        external_id="302",
        course_id="101",
        title="Test Quiz",
        time_limit_minutes=-10
    )
)

expect_invalid(
    "Invalid university ID rejection",
    lambda: LMSSnapshot(
        university_id=0,
        synced_at=datetime.now(timezone.utc)
    )
)

expect_invalid(
    "Timezone missing rejection",
    lambda: LMSAssignment(
        external_id="203",
        course_id="101",
        title="Test Assignment",
        due_date=datetime.now()
    )
)


serialized = snapshot.model_dump_json()

restored = LMSSnapshot.model_validate_json(
    serialized
)

assert restored == snapshot

print("JSON serialization: PASSED")

print("\nAll LMS academic model tests: PASSED")