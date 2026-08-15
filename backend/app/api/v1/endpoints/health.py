"""
Health Check and Diagnostics Endpoints.
Provides service liveness and database connectivity verification.
"""

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session
from sqlalchemy import text, inspect

from app.api.deps import get_db
from app.core.config import settings
from app.core.logging import logger
from app.schemas.health import HealthResponse, DatabaseHealthResponse

router = APIRouter()

CORE_TABLES = {"employees", "address", "salary", "projects", "project_employee"}


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Application Health Check",
    description="Returns the status of the FastAPI backend application and configuration status.",
)
def get_application_health() -> HealthResponse:
    from app.services.openai_service import openai_service
    return HealthResponse(
        status="ok",
        service="AI SQL Assistant API",
        version="1.0.0",
        openai_configured=openai_service.is_configured(),
    )


@router.get(
    "/health/db",
    response_model=DatabaseHealthResponse,
    summary="Database Health Check",
    description="Executes a SELECT 1 test query against PostgreSQL and checks public schema tables.",
)
def get_database_health(
    response: Response, db: Session = Depends(get_db)
) -> DatabaseHealthResponse:
    try:
        # Step 1: Execute simple SELECT 1 test query
        db.execute(text("SELECT 1;"))

        # Step 2: Query tables using SQLAlchemy inspector (works on PostgreSQL and in-memory test engines)
        inspector = inspect(db.bind)
        all_tables = inspector.get_table_names()
        found_tables = sorted([t for t in all_tables if t in CORE_TABLES])

        return DatabaseHealthResponse(
            status="ok",
            database=settings.DATABASE_NAME,
            host=settings.DATABASE_HOST,
            port=settings.DATABASE_PORT,
            tables_found=len(found_tables),
            tables=found_tables,
            message=f"Successfully connected to database '{settings.DATABASE_NAME}' at {settings.DATABASE_HOST}:{settings.DATABASE_PORT}.",
            error=None,
        )
    except Exception as exc:
        logger.error(f"Database health check failed: {exc}")
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return DatabaseHealthResponse(
            status="unhealthy",
            database=settings.DATABASE_NAME,
            host=settings.DATABASE_HOST,
            port=settings.DATABASE_PORT,
            tables_found=0,
            tables=[],
            message="Failed to connect to PostgreSQL database.",
            error=str(exc),
        )
