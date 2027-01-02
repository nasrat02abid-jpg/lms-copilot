import asyncio

from backend.integrations.moodle import MoodleAdapter

from backend.integrations.moodle_transport import (
    MockMoodleTransport
)

from backend.integrations.models import (
    LMSCourse,
    LMSAssignment,
    LMSQuiz
)

from backend.integrations.base import (
    LMSConnectionError,
    LMSAuthenticationError
)


async def run_tests():

    adapter = MoodleAdapter(
        university_id=1,
        lms_url="https://moodle.example.com",
        transport=MockMoodleTransport()
    )

    try:

        await adapter.connect()

        try:
            await adapter.get_courses()
        except LMSAuthenticationError:
            print("Unauthenticated data protection: PASSED")
        else:
            raise AssertionError("Authentication guard failed")

        authenticated = await adapter.authenticate(
            "demo-student",
            "demo-password"
        )

        assert authenticated is True
        print("Mock student authentication: PASSED")

        courses = await adapter.get_courses()

        assert len(courses) == 5
        assert all(
            isinstance(course, LMSCourse)
            for course in courses
        )

        print("Course retrieval: PASSED")

        assignments = []
        quizzes = []

        for course in courses:

            course_assignments = await adapter.get_assignments(
                course.external_id
            )

            course_quizzes = await adapter.get_quizzes(
                course.external_id
            )

            assert all(
                item.course_id == course.external_id
                for item in course_assignments
            )

            assert all(
                item.course_id == course.external_id
                for item in course_quizzes
            )

            assignments.extend(course_assignments)
            quizzes.extend(course_quizzes)

        assert len(assignments) == 3

        assert all(
            isinstance(item, LMSAssignment)
            for item in assignments
        )

        print("Assignment retrieval: PASSED")

        assert len(quizzes) == 2

        assert all(
            isinstance(item, LMSQuiz)
            for item in quizzes
        )

        print("Quiz retrieval: PASSED")
        print("Course activity filtering: PASSED")

        empty_assignments = await adapter.get_assignments(
            "104"
        )

        assert empty_assignments == []
        print("Empty activity handling: PASSED")

        try:
            await adapter.get_assignments("999")
        except ValueError:
            print("Unknown course rejection: PASSED")
        else:
            raise AssertionError("Unknown course accepted")

        print("\n--- MOCK ACADEMIC DATA ---")

        for course in courses:
            print(f"Course: {course.course_name}")

        for assignment in assignments:
            print(
                f"Assignment: {assignment.title}"
                f" | Status: {assignment.status}"
            )

        for quiz in quizzes:
            print(
                f"Quiz: {quiz.title}"
                f" | Duration: {quiz.time_limit_minutes} minutes"
            )

        print(f"\nTotal courses: {len(courses)}")
        print(f"Total assignments: {len(assignments)}")
        print(f"Total quizzes: {len(quizzes)}")

        await adapter.disconnect()

        try:
            await adapter.get_courses()
        except LMSConnectionError:
            print("Disconnected data protection: PASSED")
        else:
            raise AssertionError("Disconnected access allowed")

    finally:
        await adapter.disconnect()


asyncio.run(run_tests())

print("\nAll Moodle data retrieval tests: PASSED")