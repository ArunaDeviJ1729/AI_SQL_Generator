"""Endpoints package initialization."""
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.employees import router as employees_router
from app.api.v1.endpoints.projects import router as projects_router
from app.api.v1.endpoints.salaries import router as salaries_router
from app.api.v1.endpoints.assignments import router as assignments_router
from app.api.v1.endpoints.ai import router as ai_router

__all__ = [
    "health_router",
    "employees_router",
    "projects_router",
    "salaries_router",
    "assignments_router",
    "ai_router",
]
