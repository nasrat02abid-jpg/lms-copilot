from uuid import uuid4
from secrets import token_urlsafe

import httpx

from sqlalchemy import select
from backend.core.database import SessionLocal
from backend.core.security import hash_password
from backend.core.admin_security import create_admin_access_token
from backend.models.admin import Admin
from backend.models.academic import University, Student


BASE_URL = "http://127.0.0.1:8000"
ADMIN_URL = "/api/v1/admin/universities"
AUTH_URL = "/api/v1/auth"

suffix = uuid4().hex[:12]
test_code = f"TEST-FINAL-{suffix.upper()}"

admin_email = f"admin-{suffix}@example.com"
inactive_email = f"inactive-{suffix}@example.com"
student_email = f"student-{suffix}@example.com"

password = token_urlsafe(24)


def check(response, expected, label):
    assert response.status_code == expected, (
        f"{label}: FAILED "
        f"(expected {expected}, got {response.status_code})"
    )
    print(f"{label}: PASSED")


try:
    with SessionLocal() as db:

        university = University(
            name="Temporary Integration University",
            code=test_code,
            lms_url="https://integration.example.com",
            lms_type="moodle",
            is_active=True
        )

        admin = Admin(
            full_name="Temporary Normal Admin",
            email=admin_email,
            password_hash=hash_password(password),
            role="admin",
            is_active=True
        )

        inactive_admin = Admin(
            full_name="Temporary Inactive Admin",
            email=inactive_email,
            password_hash=hash_password(password),
            role="admin",
            is_active=False
        )

        db.add_all([university, admin, inactive_admin])
        db.flush()

        university_id = university.id
        admin_id = admin.id
        inactive_admin_id = inactive_admin.id

        db.commit()

    admin_headers = {
        "Authorization":
            f"Bearer {create_admin_access_token(admin_id)}"
    }

    inactive_headers = {
        "Authorization":
            f"Bearer {create_admin_access_token(inactive_admin_id)}"
    }

    with httpx.Client(
        base_url=BASE_URL,
        timeout=30
    ) as client:

        response = client.get(
            ADMIN_URL,
            headers=admin_headers
        )

        check(response, 200, "Normal admin university access")

        response = client.get(
            ADMIN_URL,
            headers=inactive_headers
        )

        check(response, 403, "Inactive admin access rejection")

        response = client.post(
            f"{AUTH_URL}/register",
            json={
                "full_name": "Temporary Test Student",
                "email": student_email,
                "password": password,
                "university_id": university_id,
                "preferred_language": "en"
            }
        )

        check(response, 201, "Student registration")

        login_data = {
            "email": student_email,
            "password": password
        }

        response = client.post(
            f"{AUTH_URL}/login",
            json=login_data
        )

        check(response, 200, "Active university student login")

        student_headers = {
            "Authorization":
                f"Bearer {response.json()['access_token']}"
        }

        status_url = (
            f"{ADMIN_URL}/{university_id}/status"
        )

        response = client.patch(
            status_url,
            json={"is_active": False},
            headers=admin_headers
        )

        check(response, 200, "Normal admin university deactivation")

        response = client.post(
            f"{AUTH_URL}/login",
            json=login_data
        )

        check(response, 403, "Inactive university login rejection")

        response = client.get(
            f"{AUTH_URL}/me",
            headers=student_headers
        )

        check(response, 403, "Existing student token access blocked")

        response = client.patch(
            status_url,
            json={"is_active": True},
            headers=admin_headers
        )

        check(response, 200, "University reactivation")

        response = client.post(
            f"{AUTH_URL}/login",
            json=login_data
        )

        check(response, 200, "Student access restored")

finally:
    with SessionLocal() as db:

        student = db.scalar(
            select(Student).where(
                Student.email == student_email
            )
        )

        if student is not None:
            db.delete(student)
            db.flush()

        university = db.scalar(
            select(University).where(
                University.code == test_code
            )
        )

        if university is not None:
            db.delete(university)

        admins = db.scalars(
            select(Admin).where(
                Admin.email.in_([
                    admin_email,
                    inactive_email
                ])
            )
        ).all()

        for admin in admins:
            db.delete(admin)

        db.commit()

    print("Temporary test data cleaned up.")


print("\nAll multi-university integration tests: PASSED")