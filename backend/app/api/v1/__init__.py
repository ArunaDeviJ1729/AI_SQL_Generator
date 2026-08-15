"""API v1 router registry."""
from fastapi import APIRouter
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.employees import router as employees_router
from app.api.v1.endpoints.projects import router as projects_router
from app.api.v1.endpoints.salaries import router as salaries_router
from app.api.v1.endpoints.assignments import router as assignments_router
from app.api.v1.endpoints.ai import router as ai_router

api_router = APIRouter()

api_router.include_router(health_router, tags=["Health & Diagnostics"])
api_router.include_router(employees_router, prefix="/employees", tags=["Employees"])
api_router.include_router(projects_router, prefix="/projects", tags=["Projects"])
api_router.include_router(salaries_router, prefix="/salaries", tags=["Salaries"])
api_router.include_router(assignments_router, prefix="/project-assignments", tags=["Project Assignments"])
api_router.include_router(ai_router, tags=["AI & LLM Services"])

__all__ = ["api_router"]
