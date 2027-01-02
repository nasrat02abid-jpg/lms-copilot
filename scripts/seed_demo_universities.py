from sqlalchemy import select

from backend.core.database import SessionLocal
from backend.models.academic import University

universities = [
    {
        "name": "Demo University B",
        "code": "DEMO-UNIVERSITY-B",
        "lms_url": "https://university-b.example.com",
        "lms_type": "moodle",
        "is_active": True
    },
    {
        "name": "Demo University C",
        "code": "DEMO-UNIVERSITY-C",
        "lms_url": "https://university-c.example.com",
        "lms_type": "canvas",
        "is_active": False
    }
]

with SessionLocal() as db:
    for data in universities:
        university = db.scalar(
            select(University).where(
                University.code == data["code"]
            )
        )

        if university is None:
            university = University(**data)
            db.add(university)

    db.commit()

    for data in universities:
        university = db.scalar(
            select(University).where(
                University.code == data["code"]
            )
        )

        print(
            university.id,
            university.name,
            "Active:", university.is_active
        )

print("Demo university setup: SUCCESS")
