from uuid import uuid4
from getpass import getpass

import httpx

from sqlalchemy import select
from backend.core.database import SessionLocal
from backend.core.security import create_access_token
from backend.models.academic import University


BASE_URL = "http://127.0.0.1:8000"
ADMIN_URL = "/api/v1/admin/universities"
PUBLIC_URL = "/api/v1/universities"

test_code = f"TEST-{uuid4().hex[:12].upper()}"

email = input("Admin email: ").strip()
password = getpass("Admin password: ")


def check(response, expected, label):
    assert response.status_code == expected, (
        f"{label}: FAILED "
        f"(expected {expected}, got {response.status_code})"
    )
    print(f"{label}: PASSED")


try:
    with httpx.Client(
        base_url=BASE_URL,
        timeout=30
    ) as client:

        response = client.post(
            "/api/v1/admin/auth/login",
            json={
                "email": email,
                "password": password
            }
        )

        check(response, 200, "Admin authentication")

        headers = {
            "Authorization":
                f"Bearer {response.json()['access_token']}"
        }

        response = client.get(
            f"{ADMIN_URL}/lms-types",
            headers=headers
        )

        check(response, 200, "Supported LMS types")

        assert set(response.json()["supported_types"]) == {
            "moodle", "canvas", "blackboard", "custom"
        }

        response = client.get(
            ADMIN_URL,
            headers=headers
        )

        check(response, 200, "Admin university list")

        data = {
            "name": "Temporary Test University",
            "code": test_code,
            "lms_url": "https://test.example.com",
            "lms_type": "moodle"
        }

        response = client.post(
            ADMIN_URL,
            json=data,
            headers=headers
        )

        check(response, 201, "University creation")

        university = response.json()
        university_id = university["id"]

        assert university["is_active"] is False

        print("Inactive by default: PASSED")

        detail_url = f"{ADMIN_URL}/{university_id}"
        public_detail = f"{PUBLIC_URL}/{university_id}"

        response = client.get(
            detail_url,
            headers=headers
        )

        check(response, 200, "University details")

        response = client.post(
            ADMIN_URL,
            json=data,
            headers=headers
        )

        check(response, 409, "Duplicate code rejection")

        response = client.patch(
            detail_url,
            json={
                "name": "Updated Test University",
                "lms_type": "canvas"
            },
            headers=headers
        )

        check(response, 200, "University update")

        assert response.json()["name"] == (
            "Updated Test University"
        )

        assert response.json()["lms_type"] == "canvas"

        response = client.patch(
            detail_url,
            json={},
            headers=headers
        )

        check(response, 400, "Empty update rejection")

        response = client.patch(
            detail_url,
            json={"name": None},
            headers=headers
        )

        check(response, 422, "Null update rejection")

        response = client.get(public_detail)

        check(response, 404, "Inactive university hidden")

        response = client.patch(
            f"{detail_url}/status",
            json={"is_active": True},
            headers=headers
        )

        check(response, 200, "University activation")

        assert response.json()["is_active"] is True

        response = client.get(public_detail)

        check(response, 200, "Active university visible")

        assert "lms_url" not in response.json()

        print("Public LMS URL protection: PASSED")

        response = client.patch(
            f"{detail_url}/status",
            json={"is_active": False},
            headers=headers
        )

        check(response, 200, "University deactivation")

        assert response.json()["is_active"] is False

        response = client.get(public_detail)

        check(response, 404, "Deactivated university hidden")

        response = client.get(ADMIN_URL)

        check(response, 401, "Unauthorized access rejection")

        student_headers = {
            "Authorization":
                f"Bearer {create_access_token(1)}"
        }

        response = client.get(
            ADMIN_URL,
            headers=student_headers
        )

        check(response, 401, "Student admin access rejection")

        response = client.post(
            ADMIN_URL,
            json=data,
            headers=student_headers
        )

        check(response, 401, "Student creation rejection")

        response = client.get(
            f"{ADMIN_URL}/-1",
            headers=headers
        )

        check(response, 404, "Unknown university rejection")

finally:
    with SessionLocal() as db:
        university = db.scalar(
            select(University).where(
                University.code == test_code
            )
        )

        if university is not None:
            db.delete(university)
            db.commit()

    print("Temporary university cleanup completed.")


print("\nAll university management tests: PASSED")