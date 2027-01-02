from getpass import getpass

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError

from backend.core.database import SessionLocal
from backend.core.security import hash_password
from backend.models.admin import Admin
from backend.schemas.admin import AdminLogin


def main():

    print("\nLMS Copilot - Super Admin Setup")
    print("-" * 40)

    with SessionLocal() as db:

        existing_super_admin = db.scalar(
            select(Admin).where(
                Admin.role == "super_admin"
            )
        )

        if existing_super_admin is not None:
            print("Super admin already exists.")
            return

        full_name = input("Full name: ").strip()
        email = input("Email address: ").strip()

        if not 2 <= len(full_name) <= 150:
            print("Invalid full name.")
            return

        password = getpass("Password: ")
        confirm_password = getpass("Confirm password: ")

        if not 12 <= len(password) <= 128:
            print("Password must contain 12-128 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        try:
            data = AdminLogin(
                email=email,
                password=password
            )
        except ValidationError:
            print("Invalid email or password format.")
            return

        existing_admin = db.scalar(
            select(Admin).where(
                Admin.email == data.email
            )
        )

        if existing_admin is not None:
            print("Admin email already exists.")
            return

        admin = Admin(
            full_name=full_name,
            email=data.email,
            password_hash=hash_password(password),
            role="super_admin",
            is_active=True
        )

        db.add(admin)

        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            print("Admin account could not be created.")
            return

        db.refresh(admin)

        print("\nSuper admin created successfully.")
        print(f"Admin ID: {admin.id}")
        print(f"Full name: {admin.full_name}")
        print(f"Email: {admin.email}")
        print(f"Role: {admin.role}")
        print(f"Active: {admin.is_active}")


if __name__ == "__main__":
    main()