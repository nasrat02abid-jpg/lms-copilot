from datetime import datetime
from typing import Literal
from urllib.parse import urlsplit

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)


LMSType = Literal[
    "moodle",
    "canvas",
    "blackboard",
    "custom"
]


def validate_lms_url(value: str) -> str:

    value = value.strip().rstrip("/")
    parsed = urlsplit(value)

    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("A valid HTTPS LMS URL is required.")

    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Credentials are not allowed in LMS URLs.")

    if parsed.query or parsed.fragment:
        raise ValueError("Query strings and fragments are not allowed.")

    return value


class UniversityCreate(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    name: str = Field(
        min_length=3,
        max_length=200
    )

    code: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[A-Za-z0-9-]+$"
    )

    lms_url: str = Field(
        min_length=8,
        max_length=500
    )

    lms_type: LMSType = "moodle"

    is_active: bool = False

    @field_validator("code")
    @classmethod
    def normalize_code(cls, value):
        return value.upper()

    @field_validator("lms_url")
    @classmethod
    def check_url(cls, value):
        return validate_lms_url(value)


class UniversityUpdate(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    name: str | None = Field(
        default=None,
        min_length=3,
        max_length=200
    )

    lms_url: str | None = Field(
        default=None,
        min_length=8,
        max_length=500
    )

    lms_type: LMSType | None = None

    @field_validator("lms_url")
    @classmethod
    def check_url(cls, value):

        if value is None:
            return value

        return validate_lms_url(value)


class UniversityStatusUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    is_active: bool


class AdminUniversityResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    name: str
    code: str
    lms_url: str
    lms_type: LMSType
    is_active: bool
    created_at: datetime