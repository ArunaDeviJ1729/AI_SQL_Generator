"""
Employee API Endpoints.
Provides paginated employee listing, filtering, search, and full relational detail views.
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Path, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.employee import EmployeeListItem, EmployeeDetail
from app.schemas.common import PaginatedResponse, ErrorResponse
from app.services.employee_service import get_employees, get_employee_by_id

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse[EmployeeListItem],
    status_code=status.HTTP_200_OK,
    summary="List Employees",
    description="Retrieve a paginated list of employees with search by name, city filtering, and safe sorting.",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid query parameters"},
    },
)
def list_employees(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page (max 100)"),
    search: Optional[str] = Query(None, description="Search employee name (case-insensitive substring)"),
    city: Optional[str] = Query(None, description="Filter by employee city (e.g. Chennai, Bangalore, Mumbai)"),
    sort_by: str = Query("emp_id", description="Sortable field: emp_id, name, experience, date_of_birth"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order: asc or desc"),
    db: Session = Depends(get_db),
) -> PaginatedResponse[EmployeeListItem]:
    return get_employees(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        city=city,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get(
    "/{emp_id}",
    response_model=EmployeeDetail,
    status_code=status.HTTP_200_OK,
    summary="Get Employee Detail",
    description="Retrieve comprehensive details for a specific employee including addresses, salary history, and project allocations.",
    responses={
        404: {"model": ErrorResponse, "description": "Employee not found"},
    },
)
def get_employee(
    emp_id: int = Path(..., ge=1, description="Unique Employee ID"),
    db: Session = Depends(get_db),
) -> EmployeeDetail:
    return get_employee_by_id(db=db, emp_id=emp_id)
