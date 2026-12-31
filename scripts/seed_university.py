from sqlalchemy import select

from backend.core.database import SessionLocal
from backend.models.academic import University


def seed_university():
    with SessionLocal() as db:
        university = db.scalar(
            select(University).where(
                University.code == "ABASYN-PESHAWAR"
            )
        )

        if university is None:
            university = University(
                name="Abasyn University Peshawar",
                code="ABASYN-PESHAWAR",
                lms_url="https://fall2026.auplmscs.com",
                lms_type="moodle",
                is_active=True
            )

            db.add(university)
            db.commit()
            db.refresh(university)

        print("University:", university.name)
        print("University ID:", university.id)
        print("University setup: SUCCESS")


if __name__ == "__main__":
    seed_university()
