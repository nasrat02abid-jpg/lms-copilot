from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.admin_dependencies import get_current_admin
from backend.models.admin import Admin
from backend.models.academic import University

from backend.schemas.admin_university import (
    UniversityCreate,
    UniversityUpdate,
    UniversityStatusUpdate,
    AdminUniversityResponse
)


router = APIRouter(
    prefix="/api/v1/admin/universities",
    tags=["Admin University Management"]
)


@router.get("/lms-types")
def get_supported_lms_types(
    admin: Admin = Depends(get_current_admin)
):
    return {
        "supported_types": [
            "moodle",
            "canvas",
            "blackboard",
            "custom"
        ]
    }


@router.get(
    "",
    response_model=list[AdminUniversityResponse]
)
def list_universities(
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    return db.scalars(
        select(University).order_by(University.name)
    ).all()


@router.get(
    "/{university_id}",
    response_model=AdminUniversityResponse
)
def get_university(
    university_id: int,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    university = db.get(University, university_id)

    if university is None:
        raise HTTPException(
            status_code=404,
            detail="University not found."
        )

    return university


@router.post(
    "",
    response_model=AdminUniversityResponse,
    status_code=201
)
def create_university(
    data: UniversityCreate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    existing = db.scalar(
        select(University).where(
            University.code == data.code
        )
    )

    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail="University code already exists."
        )

    university = University(**data.model_dump())

    db.add(university)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="University could not be created."
        )

    db.refresh(university)

    return university


@router.patch(
    "/{university_id}",
    response_model=AdminUniversityResponse
)
def update_university(
    university_id: int,
    data: UniversityUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    university = db.get(University, university_id)

    if university is None:
        raise HTTPException(
            status_code=404,
            detail="University not found."
        )

    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No update fields provided."
        )

    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=422,
            detail="University fields cannot be null."
        )

    for field, value in updates.items():
        setattr(university, field, value)

    db.commit()
    db.refresh(university)

    return university


@router.patch(
    "/{university_id}/status",
    response_model=AdminUniversityResponse
)
def update_university_status(
    university_id: int,
    data: UniversityStatusUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin)
):
    university = db.get(University, university_id)

    if university is None:
        raise HTTPException(
            status_code=404,
            detail="University not found."
        )

    university.is_active = data.is_active

    db.commit()
    db.refresh(university)

    return university