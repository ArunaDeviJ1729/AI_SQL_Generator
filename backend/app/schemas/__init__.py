"""Schemas package initialization."""
from app.schemas.common import (
    PaginationMetadata,
    PaginatedResponse,
    ErrorDetail,
    ErrorResponse,
)
from app.schemas.address import AddressBase, AddressResponse
from app.schemas.salary import SalaryBase, SalaryResponse, SalaryListItem
from app.schemas.project import (
    ProjectBase,
    ProjectResponse,
    ProjectListItem,
    ProjectEmployeeMember,
    ProjectDetail,
)
from app.schemas.project_assignment import ProjectAssignmentResponse
from app.schemas.employee import (
    EmployeeBase,
    EmployeeListItem,
    EmployeeProjectAllocation,
    EmployeeDetail,
)
from app.schemas.health import HealthResponse, DatabaseHealthResponse
from app.schemas.ai import AITestRequest, AITestResponse

__all__ = [
    "PaginationMetadata",
    "PaginatedResponse",
    "ErrorDetail",
    "ErrorResponse",
    "AddressBase",
    "AddressResponse",
    "SalaryBase",
    "SalaryResponse",
    "SalaryListItem",
    "ProjectBase",
    "ProjectResponse",
    "ProjectListItem",
    "ProjectEmployeeMember",
    "ProjectDetail",
    "ProjectAssignmentResponse",
    "EmployeeBase",
    "EmployeeListItem",
    "EmployeeProjectAllocation",
    "EmployeeDetail",
    "HealthResponse",
    "DatabaseHealthResponse",
    "AITestRequest",
    "AITestResponse",
]
