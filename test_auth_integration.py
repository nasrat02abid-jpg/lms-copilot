import httpx
from uuid import uuid4

BASE_URL = "http://127.0.0.1:8000/api/v1/auth"
PASSWORD = "DemoPassword123!"

client = httpx.Client(timeout=30.0)


def check(response, expected, label):
    assert response.status_code == expected, (
        f"{label}: expected {expected}, "
        f"received {response.status_code}"
    )
    print(f"{label}: PASSED")


def register_student(name):
    data = {
        "full_name": name,
        "email": f"test-{uuid4().hex}@example.com",
        "password": PASSWORD,
        "university_id": 1,
        "preferred_language": "en"
    }

    response = client.post(
        f"{BASE_URL}/register",
        json=data
    )

    check(response, 201, f"{name} registration")

    profile = response.json()

    assert "password" not in profile
    assert "password_hash" not in profile

    return data, profile


def login_student(email):
    response = client.post(
        f"{BASE_URL}/login",
        json={
            "email": email,
            "password": PASSWORD
        }
    )

    check(response, 200, "Valid login")

    return response.json()["access_token"]


def get_profile(token):
    response = client.get(
        f"{BASE_URL}/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    check(response, 200, "Protected profile")

    return response.json()


student_a, profile_a = register_student("Test Student A")
student_b, profile_b = register_student("Test Student B")

response = client.post(
    f"{BASE_URL}/register",
    json=student_a
)
check(response, 409, "Duplicate registration rejection")

response = client.post(
    f"{BASE_URL}/login",
    json={
        "email": student_a["email"],
        "password": "WrongPassword123!"
    }
)
check(response, 401, "Incorrect password rejection")

response = client.get(f"{BASE_URL}/me")
check(response, 401, "Missing token rejection")

response = client.get(
    f"{BASE_URL}/me",
    headers={"Authorization": "Bearer invalid-token"}
)
check(response, 401, "Invalid token rejection")

token_a = login_student(student_a["email"])
token_b = login_student(student_b["email"])

result_a = get_profile(token_a)
result_b = get_profile(token_b)

assert result_a["id"] == profile_a["id"]
assert result_b["id"] == profile_b["id"]
assert result_a["id"] != result_b["id"]
assert result_a["email"] == student_a["email"]
assert result_b["email"] == student_b["email"]

print("Student profile isolation: PASSED")

for profile in [result_a, result_b]:
    assert "password" not in profile
    assert "password_hash" not in profile

print("Sensitive data protection: PASSED")

client.close()

print("\nAll authentication integration tests: PASSED")
