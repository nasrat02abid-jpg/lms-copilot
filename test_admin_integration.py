from getpass import getpass

import httpx

from backend.core.security import create_access_token
from backend.core.admin_security import create_admin_access_token


BASE_URL = "http://127.0.0.1:8000"
ADMIN_URL = "/api/v1/admin/auth"

email = input("Admin email: ").strip()
password = getpass("Admin password: ")


def check(response, expected, label):
    assert response.status_code == expected, (
        f"{label}: FAILED "
        f"(expected {expected}, got {response.status_code})"
    )
    print(f"{label}: PASSED")


with httpx.Client(
    base_url=BASE_URL,
    timeout=30
) as client:

    response = client.post(
        f"{ADMIN_URL}/login",
        json={
            "email": email,
            "password": password
        }
    )

    check(response, 200, "Valid admin login")

    token = response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    response = client.get(
        f"{ADMIN_URL}/me",
        headers=headers
    )

    check(response, 200, "Admin profile access")

    profile = response.json()

    assert profile["role"] == "super_admin"
    assert profile["is_active"] is True
    assert "password_hash" not in profile
    assert "password" not in profile

    print("Admin profile data protection: PASSED")

    response = client.get(
        f"{ADMIN_URL}/permissions",
        headers=headers
    )

    check(response, 200, "Super admin permissions")
    assert response.json()["super_admin_access"] is True

    response = client.post(
        f"{ADMIN_URL}/login",
        json={
            "email": email,
            "password": "IncorrectTestPassword123!"
        }
    )

    check(response, 401, "Incorrect password rejection")

    response = client.get(
        f"{ADMIN_URL}/me"
    )

    check(response, 401, "Missing token rejection")

    response = client.get(
        f"{ADMIN_URL}/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    check(response, 401, "Invalid token rejection")

    student_token = create_access_token(1)

    response = client.get(
        f"{ADMIN_URL}/me",
        headers={
            "Authorization": f"Bearer {student_token}"
        }
    )

    check(response, 401, "Student token rejected by admin API")

    response = client.get(
        "/api/v1/auth/me",
        headers=headers
    )

    check(response, 401, "Admin token rejected by student API")

    unknown_admin_token = create_admin_access_token(
        2147483647
    )

    response = client.get(
        f"{ADMIN_URL}/me",
        headers={
            "Authorization": f"Bearer {unknown_admin_token}"
        }
    )

    check(response, 401, "Unknown admin rejection")


print("\nAll admin integration tests: PASSED")