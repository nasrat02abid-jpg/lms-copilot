from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import hash_password
from backend.models.academic import Student, University
from backend.schemas.auth import (
    StudentRegister,
    StudentResponse
)

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=StudentResponse,
    status_code=201
)
def register_student(
    data: StudentRegister,
    db: Session = Depends(get_db)
):
    university = db.get(
        University,
        data.university_id
    )

    if university is None or not university.is_active:
        raise HTTPException(
            status_code=400,
            detail="Invalid or inactive university."
        )

    existing_student = db.scalar(
        select(Student).where(
            Student.email == data.email
        )
    )

    if existing_student is not None:
        raise HTTPException(
            status_code=409,
            detail="Email already registered."
        )

    student = Student(
        full_name=data.full_name,
        email=data.email,
        password_hash=hash_password(data.password),
        university_id=data.university_id,
        preferred_language=data.preferred_language,
        is_active=True
    )

    db.add(student)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Account could not be created."
        )

    db.refresh(student)

    return student


from backend.core.security import (
    verify_password,
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from backend.schemas.auth import (
    StudentLogin,
    TokenResponse
)

DUMMY_PASSWORD_HASH = hash_password(
    "DummyPasswordForTimingProtection123!"
)


@router.post(
    "/login",
    response_model=TokenResponse
)
def login_student(
    data: StudentLogin,
    db: Session = Depends(get_db)
):
    student = db.scalar(
        select(Student).where(
            Student.email == data.email
        )
    )

    stored_hash = (
        student.password_hash
        if student is not None
        else DUMMY_PASSWORD_HASH
    )

    password_valid = verify_password(
        data.password,
        stored_hash
    )

    if student is None or not password_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not student.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is inactive."
        )

    university = db.get(
        University,
        student.university_id
    )

    if university is None or not university.is_active:
        raise HTTPException(
            status_code=403,
            detail="University is inactive."
        )

    token = create_access_token(student.id)

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


from backend.core.dependencies import get_current_student


@router.get(
    "/me",
    response_model=StudentResponse
)
def get_student_profile(
    student: Student = Depends(get_current_student)
):
    return student
