"""
Salary API Endpoints.
Provides paginated salary records with range filtering, employee filtering, and active salary filtering.
"""

from typing import Optional
from decimal import Decimal
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.salary import SalaryListItem
from app.schemas.common import PaginatedResponse, ErrorResponse
from app.services.salary_service import get_salaries

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse[SalaryListItem],
    status_code=status.HTTP_200_OK,
    summary="List Salaries",
    description="Retrieve paginated salary records filtered by min/max salary ranges, employee ID, and active status.",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid salary parameters"},
    },
)
def list_salaries(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page (max 100)"),
    min_salary: Optional[Decimal] = Query(None, ge=0, description="Minimum salary amount (INR)"),
    max_salary: Optional[Decimal] = Query(None, ge=0, description="Maximum salary amount (INR)"),
    emp_id: Optional[int] = Query(None, ge=1, description="Filter by specific Employee ID"),
    is_current: Optional[bool] = Query(None, description="Filter for active current salaries (true) or historical revisions (false)"),
    sort_by: str = Query("salary_id", description="Sortable field: salary_id, salary_amount, from_date, emp_id"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order: asc or desc"),
    db: Session = Depends(get_db),
) -> PaginatedResponse[SalaryListItem]:
    return get_salaries(
        db=db,
        page=page,
        page_size=page_size,
        min_salary=min_salary,
        max_salary=max_salary,
        emp_id=emp_id,
        is_current=is_current,
        sort_by=sort_by,
        sort_order=sort_order,
    )
