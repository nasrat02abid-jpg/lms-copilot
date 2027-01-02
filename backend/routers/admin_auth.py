from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import (
    hash_password,
    verify_password
)

from backend.core.admin_security import (
    create_admin_access_token,
    ADMIN_TOKEN_EXPIRE_MINUTES
)

from backend.models.admin import Admin
from backend.schemas.admin import (
    AdminLogin,
    AdminTokenResponse
)


router = APIRouter(
    prefix="/api/v1/admin/auth",
    tags=["Admin Authentication"]
)


DUMMY_PASSWORD_HASH = hash_password(
    "AdminDummyPasswordForTiming123!"
)


@router.post(
    "/login",
    response_model=AdminTokenResponse
)
def login_admin(
    data: AdminLogin,
    db: Session = Depends(get_db)
):

    admin = db.scalar(
        select(Admin).where(
            Admin.email == data.email
        )
    )

    stored_hash = (
        admin.password_hash
        if admin is not None
        else DUMMY_PASSWORD_HASH
    )

    password_valid = verify_password(
        data.password,
        stored_hash
    )

    if admin is None or not password_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not admin.is_active:
        raise HTTPException(
            status_code=403,
            detail="Admin account is inactive."
        )

    access_token = create_admin_access_token(
        admin.id
    )

    return AdminTokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=ADMIN_TOKEN_EXPIRE_MINUTES * 60
    )
from backend.core.admin_dependencies import (
    get_current_admin,
    require_super_admin
)

from backend.schemas.admin import AdminResponse


@router.get(
    "/me",
    response_model=AdminResponse
)
def get_admin_profile(
    admin: Admin = Depends(get_current_admin)
):
    return admin


@router.get("/permissions")
def check_super_admin_permissions(
    admin: Admin = Depends(require_super_admin)
):
    return {
        "admin_id": admin.id,
        "role": admin.role,
        "super_admin_access": True
    }