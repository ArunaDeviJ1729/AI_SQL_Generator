"""
Project Assignments API Endpoints.
Provides paginated employee-project allocations with relational metadata.
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.project_assignment import ProjectAssignmentResponse
from app.schemas.common import PaginatedResponse, ErrorResponse
from app.services.assignment_service import get_project_assignments

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse[ProjectAssignmentResponse],
    status_code=status.HTTP_200_OK,
    summary="List Project Assignments",
    description="Retrieve paginated employee-to-project allocations with filtering by employee, project, or active status.",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid query parameters"},
    },
)
def list_assignments(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page (max 100)"),
    emp_id: Optional[int] = Query(None, ge=1, description="Filter by Employee ID"),
    project_id: Optional[int] = Query(None, ge=1, description="Filter by Project ID"),
    is_active: Optional[bool] = Query(None, description="Filter for currently active (true) or past (false) assignments"),
    sort_by: str = Query("project_employee_id", description="Sortable field: project_employee_id, project_id, emp_id, from_date, to_date"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order: asc or desc"),
    db: Session = Depends(get_db),
) -> PaginatedResponse[ProjectAssignmentResponse]:
    return get_project_assignments(
        db=db,
        page=page,
        page_size=page_size,
        emp_id=emp_id,
        project_id=project_id,
        is_active=is_active,
        sort_by=sort_by,
        sort_order=sort_order,
    )
