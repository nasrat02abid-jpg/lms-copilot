from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    DateTime,
    Boolean,
    Text,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.core.database import Base


class University(Base):
    __tablename__ = "universities"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )
    name: Mapped[str] = mapped_column(
        String(200), nullable=False
    )
    code: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False
    )
    lms_url: Mapped[str] = mapped_column(
        String(500), nullable=False
    )
    lms_type: Mapped[str] = mapped_column(
        String(50), default="moodle"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )
    university_id: Mapped[int] = mapped_column(
        ForeignKey("universities.id"), index=True
    )
    full_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False
    )
    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    preferred_language: Mapped[str] = mapped_column(
        String(10), default="en"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )
    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id"), index=True
    )
    course_name: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    external_id: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )


class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id"), index=True
    )
    title: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    activity_type: Mapped[str] = mapped_column(
        String(30), nullable=False
    )
    external_id: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )
    description: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )
    due_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    status: Mapped[str] = mapped_column(
        String(50), default="pending"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
