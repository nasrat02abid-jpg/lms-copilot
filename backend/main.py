from fastapi import FastAPI

app = FastAPI(
    title="LMS Copilot API",
    description="Multi-university academic assistant backend",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "name": "LMS Copilot",
        "version": "0.1.0",
        "message": "Welcome to LMS Copilot API"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "lms-copilot-api"
    }


@app.get("/api/v1/info")
def application_info():
    return {
        "application": "LMS Copilot",
        "environment": "development",
        "ai_mode": "mock",
        "languages": [
            "English",
            "Pashto",
            "Urdu"
        ],
        "multi_university": "planned",
        "database": "configured", "database_health_endpoint": "/health/database"
    }

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from backend.core.database import engine


@app.get("/health/database")
def database_health():

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
            "engine": "PostgreSQL"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable"
        )


from backend.routers.auth import router as auth_router
app.include_router(auth_router)


from backend.routers.universities import router as university_router

app.include_router(university_router)
from backend.routers.admin_auth import router as admin_auth_router
app.include_router(admin_auth_router)
from backend.routers.admin_universities import router as admin_university_router
app.include_router(admin_university_router)