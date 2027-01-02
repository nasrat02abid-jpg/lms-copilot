from uuid import uuid4
from secrets import token_urlsafe

import httpx

from backend.core.database import SessionLocal
from backend.core.security import hash_password
from backend.core.admin_security import create_admin_access_token
from backend.models.admin import Admin


BASE_URL = "http://127.0.0.1:8000"
ADMIN_URL = "/api/v1/admin/auth"

test_ids = []
password = token_urlsafe(24)


def check(response, expected, label):
    assert response.status_code == expected, (
        f"{label}: FAILED "
        f"(expected {expected}, got {response.status_code})"
    )
    print(f"{label}: PASSED")


try:
    with SessionLocal() as db:

        normal_admin = Admin(
            full_name="Temporary Normal Admin",
            email=f"test-{uuid4().hex}@example.com",
            password_hash=hash_password(password),
            role="admin",
            is_active=True
        )

        inactive_admin = Admin(
            full_name="Temporary Inactive Admin",
            email=f"test-{uuid4().hex}@example.com",
            password_hash=hash_password(password),
            role="admin",
            is_active=False
        )

        db.add_all([normal_admin, inactive_admin])
        db.flush()

        test_ids = [
            normal_admin.id,
            inactive_admin.id
        ]

        db.commit()

    with httpx.Client(
        base_url=BASE_URL,
        timeout=30
    ) as client:

        response = client.post(
            f"{ADMIN_URL}/login",
            json={
                "email": normal_admin.email,
                "password": password
            }
        )

        check(response, 200, "Normal admin login")

        headers = {
            "Authorization":
                f"Bearer {response.json()['access_token']}"
        }

        response = client.get(
            f"{ADMIN_URL}/me",
            headers=headers
        )

        check(response, 200, "Normal admin profile access")

        assert response.json()["role"] == "admin"

        response = client.get(
            f"{ADMIN_URL}/permissions",
            headers=headers
        )

        check(
            response,
            403,
            "Normal admin denied super admin access"
        )

        response = client.post(
            f"{ADMIN_URL}/login",
            json={
                "email": inactive_admin.email,
                "password": password
            }
        )

        check(response, 403, "Inactive admin login rejection")

        inactive_token = create_admin_access_token(
            inactive_admin.id
        )

        response = client.get(
            f"{ADMIN_URL}/me",
            headers={
                "Authorization": f"Bearer {inactive_token}"
            }
        )

        check(
            response,
            403,
            "Inactive admin token rejection"
        )

finally:
    with SessionLocal() as db:
        for admin_id in test_ids:
            admin = db.get(Admin, admin_id)

            if admin is not None:
                db.delete(admin)

        db.commit()

    print("Temporary test accounts cleaned up.")


print("\nAll admin role tests: PASSED")