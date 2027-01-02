from urllib.parse import urlsplit

from backend.integrations.base import (
    BaseLMSAdapter,
    LMSConnectionError,
    LMSAuthenticationError
)

from backend.integrations.models import (
    LMSCourse,
    LMSAssignment,
    LMSQuiz
)


class CanvasAdapter(BaseLMSAdapter):
    """Foundation adapter for Canvas LMS."""

    lms_type = "canvas"

    def __init__(
        self,
        university_id: int,
        lms_url: str
    ):
        super().__init__(
            university_id=university_id,
            lms_url=lms_url
        )

        self._validate_url()

        self._connected = False
        self._authenticated = False

    def _validate_url(self) -> None:
        """Validate the basic Canvas URL format."""

        parsed = urlsplit(self.lms_url)

        if parsed.scheme != "https":
            raise ValueError(
                "Canvas URL must use HTTPS."
            )

        if not parsed.hostname:
            raise ValueError(
                "Invalid Canvas hostname."
            )

        if (
            parsed.username is not None
            or parsed.password is not None
        ):
            raise ValueError(
                "URL credentials are not allowed."
            )

        if parsed.query or parsed.fragment:
            raise ValueError(
                "URL queries and fragments are not allowed."
            )

    @property
    def is_connected(self) -> bool:
        return self._connected

    @property
    def is_authenticated(self) -> bool:
        return self._authenticated

    def _require_connection(self) -> None:

        if not self._connected:
            raise LMSConnectionError(
                "Canvas connection is not initialized."
            )

    def _require_authentication(self) -> None:

        self._require_connection()

        if not self._authenticated:
            raise LMSAuthenticationError(
                "Canvas authentication is required."
            )

    async def connect(self) -> None:

        raise NotImplementedError(
            "Canvas transport is not implemented yet."
        )

    async def authenticate(
        self,
        username: str,
        password: str
    ) -> bool:

        self._require_connection()

        raise NotImplementedError(
            "Canvas authentication is not implemented yet."
        )

    async def get_courses(self) -> list[LMSCourse]:

        self._require_authentication()

        raise NotImplementedError(
            "Canvas course retrieval is not implemented yet."
        )

    async def get_assignments(
        self,
        course_id: str
    ) -> list[LMSAssignment]:

        self._require_authentication()

        raise NotImplementedError(
            "Canvas assignment retrieval is not implemented yet."
        )

    async def get_quizzes(
        self,
        course_id: str
    ) -> list[LMSQuiz]:

        self._require_authentication()

        raise NotImplementedError(
            "Canvas quiz retrieval is not implemented yet."
        )

    async def disconnect(self) -> None:

        self._authenticated = False
        self._connected = False