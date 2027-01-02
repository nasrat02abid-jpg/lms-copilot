from fastapi import Depends, HTTPException
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.admin_security import (
    decode_admin_access_token
)
from backend.models.admin import Admin


admin_bearer_scheme = HTTPBearer(
    auto_error=False,
    scheme_name="AdminBearer"
)


def get_current_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        admin_bearer_scheme
    ),
    db: Session = Depends(get_db)
) -> Admin:

    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or expired admin token.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise unauthorized

    admin_id = decode_admin_access_token(
        credentials.credentials
    )

    if admin_id is None:
        raise unauthorized

    admin = db.get(Admin, admin_id)

    if admin is None:
        raise unauthorized

    if not admin.is_active:
        raise HTTPException(
            status_code=403,
            detail="Admin account is inactive."
        )

    if admin.role not in ("admin", "super_admin"):
        raise HTTPException(
            status_code=403,
            detail="Invalid admin role."
        )

    return admin


def require_super_admin(
    admin: Admin = Depends(get_current_admin)
) -> Admin:

    if admin.role != "super_admin":
        raise HTTPException(
            status_code=403,
            detail="Super admin permission required."
        )

    return admin