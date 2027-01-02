from abc import ABC, abstractmethod

from backend.integrations.models import (
    LMSCourse,
    LMSAssignment,
    LMSQuiz
)


class LMSAdapterError(Exception):
    """Base exception for LMS integration errors."""


class LMSAuthenticationError(LMSAdapterError):
    """Raised when LMS authentication fails."""


class LMSConnectionError(LMSAdapterError):
    """Raised when an LMS connection fails."""


class BaseLMSAdapter(ABC):
    """Common interface for all university LMS adapters."""

    def __init__(self, university_id: int, lms_url: str):
        if university_id <= 0:
            raise ValueError("Invalid university ID.")

        self.university_id = university_id
        self.lms_url = lms_url.rstrip("/")

    @abstractmethod
    async def connect(self) -> None:
        """Initialize the LMS connection."""
        raise NotImplementedError

    @abstractmethod
    async def authenticate(
        self,
        username: str,
        password: str
    ) -> bool:
        """Authenticate an authorized LMS user."""
        raise NotImplementedError

    @abstractmethod
    async def get_courses(self) -> list[LMSCourse]:
        """Retrieve courses for the authenticated user."""
        raise NotImplementedError

    @abstractmethod
    async def get_assignments(
        self,
        course_id: str
    ) -> list[LMSAssignment]:
        """Retrieve assignments for a course."""
        raise NotImplementedError

    @abstractmethod
    async def get_quizzes(
        self,
        course_id: str
    ) -> list[LMSQuiz]:
        """Retrieve quizzes for a course."""
        raise NotImplementedError

    @abstractmethod
    async def disconnect(self) -> None:
        """Close the LMS connection and release resources."""
        raise NotImplementedError