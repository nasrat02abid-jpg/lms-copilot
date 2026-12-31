from fastapi import Depends, HTTPException
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import decode_access_token
from backend.models.academic import Student, University


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_student(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db)
) -> Student:

    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or expired access token.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise unauthorized

    student_id = decode_access_token(
        credentials.credentials
    )

    if student_id is None:
        raise unauthorized

    student = db.get(Student, student_id)

    if student is None:
        raise unauthorized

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

    return student
