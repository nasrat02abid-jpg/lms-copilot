import asyncio

from backend.integrations.moodle import MoodleAdapter

from backend.integrations.moodle_transport import (
    MockMoodleTransport
)

from backend.integrations.sync import (
    AcademicSyncService
)

from backend.integrations.models import LMSSnapshot

from backend.integrations.base import (
    LMSAuthenticationError,
    LMSAdapterError
)


class DuplicateCourseTransport(MockMoodleTransport):

    async def get_courses(self):

        courses = await super().get_courses()

        return courses + [courses[0].copy()]


class FailingTransport(MockMoodleTransport):

    async def get_courses(self):

        raise LMSAdapterError(
            "Simulated retrieval failure."
        )


def create_adapter(university_id=1, transport=None):

    return MoodleAdapter(
        university_id=university_id,
        lms_url="https://moodle.example.com",
        transport=(
            transport
            if transport is not None
            else MockMoodleTransport()
        )
    )


async def run_tests():

    adapter = create_adapter()

    service = AcademicSyncService(adapter)

    snapshot = await service.sync(
        "demo-student",
        "demo-password"
    )

    assert isinstance(snapshot, LMSSnapshot)

    print("Academic snapshot creation: PASSED")

    assert snapshot.university_id == 1

    print("University association: PASSED")

    assert len(snapshot.courses) == 5
    assert len(snapshot.assignments) == 3
    assert len(snapshot.quizzes) == 2

    print("Complete academic data retrieval: PASSED")

    assert snapshot.synced_at.utcoffset() is not None

    print("Timezone-aware sync timestamp: PASSED")

    assert adapter.is_connected is False
    assert adapter.is_authenticated is False

    print("Automatic session cleanup: PASSED")

    serialized = snapshot.model_dump_json()

    restored = LMSSnapshot.model_validate_json(
        serialized
    )

    assert restored == snapshot

    print("Snapshot JSON serialization: PASSED")

    assert "demo-password" not in serialized
    assert "demo-student" not in serialized

    print("Credential exclusion: PASSED")

    try:

        await service.sync(
            "demo-student",
            "wrong-password"
        )

    except LMSAuthenticationError:

        print("Invalid credentials protection: PASSED")

    else:

        raise AssertionError(
            "Invalid credentials accepted."
        )

    assert adapter.is_connected is False
    assert adapter.is_authenticated is False

    print("Failed authentication cleanup: PASSED")

    second_adapter = create_adapter(
        university_id=2
    )

    second_service = AcademicSyncService(
        second_adapter
    )

    second_snapshot = await second_service.sync(
        "demo-student",
        "demo-password"
    )

    assert second_snapshot.university_id == 2
    assert snapshot.university_id == 1

    print("Separate university association: PASSED")

    duplicate_adapter = create_adapter(
        transport=DuplicateCourseTransport()
    )

    duplicate_service = AcademicSyncService(
        duplicate_adapter
    )

    try:

        await duplicate_service.sync(
            "demo-student",
            "demo-password"
        )

    except LMSAdapterError:

        print("Duplicate course rejection: PASSED")

    else:

        raise AssertionError(
            "Duplicate course accepted."
        )

    assert duplicate_adapter.is_connected is False

    print("Duplicate record failure cleanup: PASSED")

    failing_adapter = create_adapter(
        transport=FailingTransport()
    )

    failing_service = AcademicSyncService(
        failing_adapter
    )

    try:

        await failing_service.sync(
            "demo-student",
            "demo-password"
        )

    except LMSAdapterError:

        print("Retrieval failure handling: PASSED")

    else:

        raise AssertionError(
            "Retrieval failure was ignored."
        )

    assert failing_adapter.is_connected is False
    assert failing_adapter.is_authenticated is False

    print("Retrieval failure cleanup: PASSED")

    print("\n--- MOCK ACADEMIC SNAPSHOT ---")

    print(f"University ID: {snapshot.university_id}")
    print(f"Courses: {len(snapshot.courses)}")
    print(f"Assignments: {len(snapshot.assignments)}")
    print(f"Quizzes: {len(snapshot.quizzes)}")
    print(f"Synced at: {snapshot.synced_at}")

    print("\nAll Moodle sync tests: PASSED")


asyncio.run(run_tests())