"""API v1 router registry."""
from fastapi import APIRouter
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.employees import router as employees_router
from app.api.v1.endpoints.projects import router as projects_router
from app.api.v1.endpoints.salaries import router as salaries_router
from app.api.v1.endpoints.assignments import router as assignments_router
from app.api.v1.endpoints.ai import router as ai_router
from app.api.v1.endpoints.schema import router as schema_router
from app.api.v1.endpoints.connections import router as connections_router
from app.api.v1.endpoints.queries import router as queries_router
from app.api.v1.endpoints.security import router as security_router
from app.api.v1.endpoints.monitoring import router as monitoring_router
from app.api.v1.endpoints.benchmark import router as benchmark_router

api_router = APIRouter()

api_router.include_router(health_router, tags=["Health & Diagnostics"])
api_router.include_router(employees_router, prefix="/employees", tags=["Employees"])
api_router.include_router(projects_router, prefix="/projects", tags=["Projects"])
api_router.include_router(salaries_router, prefix="/salaries", tags=["Salaries"])
api_router.include_router(assignments_router, prefix="/project-assignments", tags=["Project Assignments"])
api_router.include_router(ai_router, tags=["AI & LLM Services"])
api_router.include_router(schema_router, prefix="/schema", tags=["Schema Explorer"])
api_router.include_router(connections_router, prefix="/connections", tags=["Database Connections"])
api_router.include_router(queries_router, prefix="/queries", tags=["Query History"])
api_router.include_router(security_router, prefix="/security", tags=["Security & RBAC"])
api_router.include_router(monitoring_router, prefix="/monitoring", tags=["Monitoring & Telemetry"])
api_router.include_router(benchmark_router, prefix="/benchmark", tags=["30-Q Benchmark"])

__all__ = ["api_router"]

