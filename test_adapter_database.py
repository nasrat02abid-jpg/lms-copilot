import asyncio
from uuid import uuid4

from sqlalchemy import select

from backend.core.database import SessionLocal
from backend.models.academic import University

from backend.integrations.factory import LMSAdapterFactory
from backend.integrations.moodle import MoodleAdapter
from backend.integrations.canvas import CanvasAdapter
from backend.integrations.blackboard import BlackboardAdapter
from backend.integrations.custom_lms import CustomLMSAdapter

from backend.integrations.sync import AcademicSyncService


async def run_tests():

    db = SessionLocal()

    suffix = uuid4().hex[:8].upper()

    adapter_types = {
        "moodle": MoodleAdapter,
        "canvas": CanvasAdapter,
        "blackboard": BlackboardAdapter,
        "custom": CustomLMSAdapter
    }

    universities = {}
    adapters = []

    try:

        for lms_type in adapter_types:

            university = University(
                name=f"Integration Test {lms_type}",
                code=f"TEST-{lms_type.upper()}-{suffix}",
                lms_url=f"https://{lms_type}.example.com",
                lms_type=lms_type,
                is_active=True
            )

            db.add(university)
            universities[lms_type] = university

        inactive = University(
            name="Inactive Integration Test",
            code=f"TEST-INACTIVE-{suffix}",
            lms_url="https://inactive.example.com",
            lms_type="moodle",
            is_active=False
        )

        db.add(inactive)
        db.flush()

        print("Temporary university records: PASSED")

        for lms_type, expected_class in adapter_types.items():

            university = universities[lms_type]

            adapter = LMSAdapterFactory.create_for_university(
                db,
                university.id
            )

            adapters.append(adapter)

            assert isinstance(adapter, expected_class)
            assert adapter.university_id == university.id
            assert adapter.lms_url == university.lms_url

            print(
                f"Database {lms_type} adapter selection: PASSED"
            )

        try:

            LMSAdapterFactory.create_for_university(
                db,
                inactive.id
            )

        except ValueError:

            print("Inactive university protection: PASSED")

        else:

            raise AssertionError(
                "Inactive university was accepted."
            )

        try:

            LMSAdapterFactory.create_for_university(
                db,
                -1
            )

        except ValueError:

            print("Unknown university protection: PASSED")

        else:

            raise AssertionError(
                "Unknown university was accepted."
            )

        moodle_university = universities["moodle"]

        first = LMSAdapterFactory.create_for_university(
            db,
            moodle_university.id,
            mock_mode=True
        )

        second = LMSAdapterFactory.create_for_university(
            db,
            moodle_university.id,
            mock_mode=True
        )

        adapters.extend([first, second])

        assert first is not second

        print("Independent adapter creation: PASSED")

        await first.connect()

        authenticated = await first.authenticate(
            "demo-student",
            "demo-password"
        )

        assert authenticated is True
        assert second.is_authenticated is False
        assert second.is_connected is False

        print("Independent session protection: PASSED")

        await first.disconnect()

        service = AcademicSyncService(first)

        snapshot = await service.sync(
            "demo-student",
            "demo-password"
        )

        assert snapshot.university_id == moodle_university.id

        print("Database university association: PASSED")

        assert len(snapshot.courses) == 5
        assert len(snapshot.assignments) == 3
        assert len(snapshot.quizzes) == 2

        print("Database factory academic sync: PASSED")

        assert first.is_connected is False
        assert first.is_authenticated is False

        print("Automatic session cleanup: PASSED")

        print("\n--- MOCK INTEGRATION SUMMARY ---")

        print(f"University ID: {snapshot.university_id}")
        print(f"Courses: {len(snapshot.courses)}")
        print(f"Assignments: {len(snapshot.assignments)}")
        print(f"Quizzes: {len(snapshot.quizzes)}")

    finally:

        try:

            for adapter in adapters:
                await adapter.disconnect()

        finally:

            db.rollback()
            db.close()

    with SessionLocal() as verification_db:

        remaining = verification_db.scalars(
            select(University).where(
                University.code.like(f"TEST-%-{suffix}")
            )
        ).all()

        assert len(remaining) == 0

        print("Temporary database records rollback: PASSED")

    print("\nAll database adapter integration tests: PASSED")


if __name__ == "__main__":

    asyncio.run(run_tests())