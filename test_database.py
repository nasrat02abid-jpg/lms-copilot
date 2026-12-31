from sqlalchemy import text
from backend.core.database import engine

with engine.connect() as connection:

    result = connection.execute(
        text("SELECT current_database(), current_user")
    ).one()

    assert result[0] == "lms_copilot"
    assert result[1] == "lms_copilot_user"

    print("Database:", result[0])
    print("Username:", result[1])
    print("PostgreSQL connection: SUCCESS")
