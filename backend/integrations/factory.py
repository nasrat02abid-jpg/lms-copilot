from sqlalchemy.orm import Session

from backend.integrations.base import BaseLMSAdapter

from backend.integrations.moodle import MoodleAdapter
from backend.integrations.canvas import CanvasAdapter
from backend.integrations.blackboard import BlackboardAdapter
from backend.integrations.custom_lms import CustomLMSAdapter

from backend.integrations.moodle_transport import (
    MockMoodleTransport
)

from backend.services.university_config import (
    UniversityConfig,
    get_university_config
)


class LMSAdapterFactory:
    """Create LMS adapters from university configuration."""

    SUPPORTED_TYPES = (
        "moodle",
        "canvas",
        "blackboard",
        "custom"
    )

    @classmethod
    def get_supported_types(cls) -> list[str]:
        return list(cls.SUPPORTED_TYPES)

    @classmethod
    def create(
        cls,
        config: UniversityConfig,
        *,
        mock_mode: bool = False
    ) -> BaseLMSAdapter:

        lms_type = config.lms_type.strip().lower()

        if lms_type not in cls.SUPPORTED_TYPES:
            raise ValueError("Unsupported LMS type.")

        if mock_mode and lms_type != "moodle":
            raise ValueError(
                "Mock mode is currently available only for Moodle."
            )

        if lms_type == "moodle":

            transport = (
                MockMoodleTransport()
                if mock_mode
                else None
            )

            return MoodleAdapter(
                university_id=config.university_id,
                lms_url=config.lms_url,
                transport=transport
            )

        if lms_type == "canvas":

            return CanvasAdapter(
                university_id=config.university_id,
                lms_url=config.lms_url
            )

        if lms_type == "blackboard":

            return BlackboardAdapter(
                university_id=config.university_id,
                lms_url=config.lms_url
            )

        if lms_type == "custom":

            return CustomLMSAdapter(
                university_id=config.university_id,
                lms_url=config.lms_url
            )

        raise ValueError("Unable to create LMS adapter.")

    @classmethod
    def create_for_university(
        cls,
        db: Session,
        university_id: int,
        *,
        mock_mode: bool = False
    ) -> BaseLMSAdapter:

        config = get_university_config(
            db,
            university_id
        )

        return cls.create(
            config,
            mock_mode=mock_mode
        )