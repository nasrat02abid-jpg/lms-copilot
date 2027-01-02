from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    AwareDatetime
)


ActivityStatus = Literal[
    "pending",
    "submitted",
    "completed",
    "unknown"
]


class LMSCourse(BaseModel):
    """Standard course data returned by LMS adapters."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    external_id: str = Field(min_length=1)
    course_name: str = Field(min_length=1)
    course_code: str | None = None
    course_url: str | None = None


class LMSActivity(BaseModel):
    """Common academic activity data."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    external_id: str = Field(min_length=1)
    course_id: str = Field(min_length=1)
    title: str = Field(min_length=1)

    description: str | None = None
    due_date: AwareDatetime | None = None
    status: ActivityStatus = "unknown"
    activity_url: str | None = None


class LMSAssignment(LMSActivity):
    """Standard assignment data."""

    activity_type: Literal["assignment"] = "assignment"


class LMSQuiz(LMSActivity):
    """Standard quiz data."""

    activity_type: Literal["quiz"] = "quiz"

    opens_at: AwareDatetime | None = None

    time_limit_minutes: int | None = Field(
        default=None,
        gt=0
    )

    attempts_allowed: int | None = Field(
        default=None,
        ge=0
    )


class LMSSnapshot(BaseModel):
    """Academic data collected from one LMS connection."""

    model_config = ConfigDict(extra="forbid")

    university_id: int = Field(gt=0)
    synced_at: AwareDatetime

    courses: list[LMSCourse] = Field(
        default_factory=list
    )

    assignments: list[LMSAssignment] = Field(
        default_factory=list
    )

    quizzes: list[LMSQuiz] = Field(
        default_factory=list
    )