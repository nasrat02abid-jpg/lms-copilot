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

from backend.integrations.moodle_transport import (
    MoodleTransport
)


class MoodleAdapter(BaseLMSAdapter):
    """Moodle LMS integration adapter."""

    lms_type = "moodle"

    def __init__(
        self,
        university_id: int,
        lms_url: str,
        transport: MoodleTransport | None = None
    ):
        super().__init__(
            university_id=university_id,
            lms_url=lms_url
        )

        self._validate_url()

        self._transport = transport
        self._connected = False
        self._authenticated = False

    def _validate_url(self) -> None:
        """Validate the basic LMS URL format."""

        parsed = urlsplit(self.lms_url)

        if parsed.scheme != "https":
            raise ValueError(
                "Moodle URL must use HTTPS."
            )

        if not parsed.hostname:
            raise ValueError(
                "Invalid Moodle hostname."
            )

        if parsed.username is not None:
            raise ValueError(
                "URL credentials are not allowed."
            )

        if parsed.password is not None:
            raise ValueError(
                "URL credentials are not allowed."
            )

        if parsed.query or parsed.fragment:
            raise ValueError(
                "URL queries and fragments are not allowed."
            )

    @property
    def is_connected(self) -> bool:
        """Return the current connection state."""

        return self._connected

    @property
    def is_authenticated(self) -> bool:
        """Return the current authentication state."""

        return self._authenticated

    def _require_connection(self) -> None:
        """Ensure that the connection is initialized."""

        if not self._connected:
            raise LMSConnectionError(
                "Moodle connection is not initialized."
            )

    def _require_authentication(self) -> None:
        """Ensure that the session is authenticated."""

        self._require_connection()

        if not self._authenticated:
            raise LMSAuthenticationError(
                "Moodle authentication is required."
            )

    async def connect(self) -> None:
        """Initialize the configured Moodle transport."""

        if self._transport is None:
            raise NotImplementedError(
                "Moodle transport is not configured."
            )

        if self._connected:
            await self.disconnect()

        self._connected = False
        self._authenticated = False

        try:
            await self._transport.connect(
                self.lms_url
            )

        except Exception:
            await self.disconnect()

            raise LMSConnectionError(
                "Unable to initialize Moodle connection."
            ) from None

        self._connected = True

    async def authenticate(
        self,
        username: str,
        password: str
    ) -> bool:
        """Authenticate a student through the transport."""

        self._require_connection()

        self._authenticated = False

        if not username.strip() or not password:
            await self.disconnect()
            return False

        try:
            result = await self._transport.authenticate(
                username,
                password
            )

        except Exception:
            await self.disconnect()

            raise LMSAuthenticationError(
                "Moodle authentication failed."
            ) from None

        self._authenticated = result is True

        if not self._authenticated:
            await self.disconnect()

        return self._authenticated

    async def get_courses(self) -> list[LMSCourse]:
        """Retrieve and validate student courses."""

        self._require_authentication()

        records = await self._transport.get_courses()

        return [
            LMSCourse.model_validate(record)
            for record in records
        ]

    async def get_assignments(
        self,
        course_id: str
    ) -> list[LMSAssignment]:
        """Retrieve and validate course assignments."""

        self._require_authentication()

        records = await self._transport.get_assignments(
            course_id
        )

        assignments = [
            LMSAssignment.model_validate(record)
            for record in records
        ]

        if any(
            item.course_id != course_id
            for item in assignments
        ):
            raise ValueError(
                "Assignment course mismatch."
            )

        return assignments

    async def get_quizzes(
        self,
        course_id: str
    ) -> list[LMSQuiz]:
        """Retrieve and validate course quizzes."""

        self._require_authentication()

        records = await self._transport.get_quizzes(
            course_id
        )

        quizzes = [
            LMSQuiz.model_validate(record)
            for record in records
        ]

        if any(
            item.course_id != course_id
            for item in quizzes
        ):
            raise ValueError(
                "Quiz course mismatch."
            )

        return quizzes

    async def disconnect(self) -> None:
        """Close the transport and clear session state."""

        try:
            if self._transport is not None:
                await self._transport.disconnect()

        finally:
            self._authenticated = False
            self._connected = False