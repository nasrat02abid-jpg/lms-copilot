import httpx

from sqlalchemy import select
from backend.core.database import SessionLocal
from backend.models.academic import University

BASE_URL = "http://127.0.0.1:8000/api/v1/universities"

with SessionLocal() as db:
    active = db.scalar(
        select(University).where(
            University.code == "DEMO-UNIVERSITY-B"
        )
    )

    inactive = db.scalar(
        select(University).where(
            University.code == "DEMO-UNIVERSITY-C"
        )
    )

    assert active is not None
    assert inactive is not None

    active_id = active.id
    inactive_id = inactive.id

with httpx.Client(timeout=30.0) as client:
    response = client.get(BASE_URL)
    assert response.status_code == 200

    universities = response.json()
    ids = [item["id"] for item in universities]

    assert len(universities) >= 2
    assert active_id in ids
    print("Multiple university listing: PASSED")

    assert inactive_id not in ids
    print("Inactive university filtering: PASSED")

    response = client.get(f"{BASE_URL}/{active_id}")
    assert response.status_code == 200
    assert response.json()["id"] == active_id
    print("University details: PASSED")

    response = client.get(f"{BASE_URL}/{inactive_id}")
    assert response.status_code == 404
    print("Inactive university rejection: PASSED")

    response = client.get(f"{BASE_URL}/-1")
    assert response.status_code == 404
    print("Unknown university rejection: PASSED")

    for university in universities:
        assert "lms_url" not in university
        assert "password" not in university

    print("Internal configuration protection: PASSED")

print("\nAll university tests: PASSED")
