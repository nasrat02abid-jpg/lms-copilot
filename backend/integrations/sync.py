from datetime import datetime, timezone

from backend.integrations.base import (
    BaseLMSAdapter,
    LMSAuthenticationError,
    LMSAdapterError
)

from backend.integrations.models import LMSSnapshot


class AcademicSyncService:
    """Collect academic data from an LMS adapter."""

    def __init__(self, adapter: BaseLMSAdapter):
        self.adapter = adapter

    async def sync(
        self,
        username: str,
        password: str
    ) -> LMSSnapshot:
        """Authenticate and collect academic records."""

        try:
            await self.adapter.connect()

            authenticated = await self.adapter.authenticate(
                username,
                password
            )

            if not authenticated:
                raise LMSAuthenticationError(
                    "Invalid LMS credentials."
                )

            courses = await self.adapter.get_courses()

            assignments = []
            quizzes = []

            course_ids = set()
            assignment_ids = set()
            quiz_ids = set()

            for course in courses:

                course_id = course.external_id

                if course_id in course_ids:
                    raise LMSAdapterError(
                        "Duplicate course detected."
                    )

                course_ids.add(course_id)

                course_assignments = (
                    await self.adapter.get_assignments(
                        course_id
                    )
                )

                course_quizzes = (
                    await self.adapter.get_quizzes(
                        course_id
                    )
                )

                for assignment in course_assignments:

                    if assignment.course_id != course_id:
                        raise LMSAdapterError(
                            "Assignment course mismatch."
                        )

                    key = (
                        course_id,
                        assignment.external_id
                    )

                    if key in assignment_ids:
                        raise LMSAdapterError(
                            "Duplicate assignment detected."
                        )

                    assignment_ids.add(key)
                    assignments.append(assignment)

                for quiz in course_quizzes:

                    if quiz.course_id != course_id:
                        raise LMSAdapterError(
                            "Quiz course mismatch."
                        )

                    key = (
                        course_id,
                        quiz.external_id
                    )

                    if key in quiz_ids:
                        raise LMSAdapterError(
                            "Duplicate quiz detected."
                        )

                    quiz_ids.add(key)
                    quizzes.append(quiz)

            return LMSSnapshot(
                university_id=self.adapter.university_id,
                synced_at=datetime.now(timezone.utc),
                courses=courses,
                assignments=assignments,
                quizzes=quizzes
            )

        finally:
            await self.adapter.disconnect()