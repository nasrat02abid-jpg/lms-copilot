from abc import ABC, abstractmethod
from secrets import compare_digest

from backend.integrations.base import (
    LMSAuthenticationError
)

from backend.integrations.moodle_demo_data import (
    get_demo_courses,
    get_demo_assignments,
    get_demo_quizzes
)


class MoodleTransport(ABC):

    @abstractmethod
    async def connect(self, lms_url: str) -> None:
        raise NotImplementedError

    @abstractmethod
    async def authenticate(
        self,
        username: str,
        password: str
    ) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def get_courses(self) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    async def get_assignments(
        self,
        course_id: str
    ) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    async def get_quizzes(
        self,
        course_id: str
    ) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    async def disconnect(self) -> None:
        raise NotImplementedError


class MockMoodleTransport(MoodleTransport):

    def __init__(self):
        self.connected = False
        self.authenticated = False

    async def connect(self, lms_url: str) -> None:
        self.connected = True
        self.authenticated = False

    async def authenticate(
        self,
        username: str,
        password: str
    ) -> bool:

        self.authenticated = False

        if not self.connected:
            return False

        valid_username = compare_digest(
            username.encode("utf-8"),
            b"demo-student"
        )

        valid_password = compare_digest(
            password.encode("utf-8"),
            b"demo-password"
        )

        self.authenticated = (
            valid_username and valid_password
        )

        return self.authenticated

    def _require_authentication(self):

        if not self.connected or not self.authenticated:
            raise LMSAuthenticationError(
                "An authenticated session is required."
            )

    def _validate_course(self, course_id: str):

        course_ids = {
            course["external_id"]
            for course in get_demo_courses()
        }

        if course_id not in course_ids:
            raise ValueError("Course not found.")

    async def get_courses(self) -> list[dict]:

        self._require_authentication()

        return get_demo_courses()

    async def get_assignments(
        self,
        course_id: str
    ) -> list[dict]:

        self._require_authentication()
        self._validate_course(course_id)

        return get_demo_assignments(course_id)

    async def get_quizzes(
        self,
        course_id: str
    ) -> list[dict]:

        self._require_authentication()
        self._validate_course(course_id)

        return get_demo_quizzes(course_id)

    async def disconnect(self) -> None:

        self.authenticated = False
        self.connected = False