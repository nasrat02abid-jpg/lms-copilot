from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models.academic import University
from backend.schemas.university import UniversityResponse


router = APIRouter(
    prefix="/api/v1/universities",
    tags=["Universities"]
)


@router.get(
    "",
    response_model=list[UniversityResponse]
)
def list_universities(
    db: Session = Depends(get_db)
):
    universities = db.scalars(
        select(University)
        .where(University.is_active.is_(True))
        .order_by(University.name)
    ).all()

    return universities


@router.get(
    "/{university_id}",
    response_model=UniversityResponse
)
def get_university(
    university_id: int,
    db: Session = Depends(get_db)
):
    university = db.get(
        University,
        university_id
    )

    if university is None or not university.is_active:
        raise HTTPException(
            status_code=404,
            detail="University not found."
        )

    return university
