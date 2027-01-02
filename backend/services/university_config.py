from dataclasses import dataclass
from urllib.parse import urlsplit

from sqlalchemy.orm import Session
from backend.models.academic import University


SUPPORTED_LMS_TYPES = {
    "moodle",
    "canvas",
    "blackboard",
    "custom"
}


@dataclass(frozen=True)
class UniversityConfig:
    university_id: int
    name: str
    code: str
    lms_url: str
    lms_type: str


def get_university_config(
    db: Session,
    university_id: int
) -> UniversityConfig:

    university = db.get(
        University,
        university_id
    )

    if university is None:
        raise ValueError("University not found.")

    if not university.is_active:
        raise ValueError("University is inactive.")

    lms_type = university.lms_type.strip().lower()

    if lms_type not in SUPPORTED_LMS_TYPES:
        raise ValueError("Unsupported LMS type.")

    url = urlsplit(university.lms_url)

    if (
        url.scheme != "https"
        or not url.hostname
        or url.username is not None
        or url.password is not None
    ):
        raise ValueError("Invalid LMS URL.")

    return UniversityConfig(
        university_id=university.id,
        name=university.name,
        code=university.code,
        lms_url=university.lms_url.rstrip("/"),
        lms_type=lms_type
    )
