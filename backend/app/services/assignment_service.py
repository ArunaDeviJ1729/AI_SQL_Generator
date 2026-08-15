"""
Project Assignment Service Layer.
Handles database queries, filtering, sorting, pagination, and data transformation for Project Allocations.
"""

from typing import Optional, List
import math
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc

from app.models.project_employee import ProjectEmployee
from app.models.project import Project
from app.models.employee import Employee
from app.schemas.project_assignment import ProjectAssignmentResponse
from app.schemas.common import PaginationMetadata, PaginatedResponse
from app.utils.exceptions import ValidationError

SORTABLE_ASSIGNMENT_FIELDS = {
    "project_employee_id": ProjectEmployee.project_employee_id,
    "project_id": ProjectEmployee.project_id,
    "emp_id": ProjectEmployee.emp_id,
    "from_date": ProjectEmployee.from_date,
    "to_date": ProjectEmployee.to_date,
}


def get_project_assignments(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    emp_id: Optional[int] = None,
    project_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    sort_by: str = "project_employee_id",
    sort_order: str = "asc",
) -> PaginatedResponse[ProjectAssignmentResponse]:
    """Retrieve paginated and filtered list of employee-project assignments with names."""
    if page < 1:
        raise ValidationError("Page number must be at least 1.", code="INVALID_PAGINATION")
    if page_size < 1 or page_size > 100:
        raise ValidationError("Page size must be between 1 and 100.", code="INVALID_PAGINATION")

    sort_field = SORTABLE_ASSIGNMENT_FIELDS.get(sort_by.lower())
    if not sort_field:
        allowed = ", ".join(SORTABLE_ASSIGNMENT_FIELDS.keys())
        raise ValidationError(
            f"Invalid sort field '{sort_by}'. Allowed fields: {allowed}",
            code="INVALID_SORT_FIELD",
        )

    query = (
        db.query(
            ProjectEmployee,
            Project.project_name,
            Employee.name.label("employee_name"),
        )
        .join(Project, ProjectEmployee.project_id == Project.project_id)
        .join(Employee, ProjectEmployee.emp_id == Employee.emp_id)
    )

    # Filter: emp_id
    if emp_id is not None:
        query = query.filter(ProjectEmployee.emp_id == emp_id)

    # Filter: project_id
    if project_id is not None:
        query = query.filter(ProjectEmployee.project_id == project_id)

    # Filter: is_active
    if is_active is not None:
        if is_active:
            query = query.filter(ProjectEmployee.to_date.is_(None))
        else:
            query = query.filter(ProjectEmployee.to_date.isnot(None))

    total = query.count()
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    # Sorting
    if sort_order.lower() == "desc":
        query = query.order_by(desc(sort_field))
    else:
        query = query.order_by(asc(sort_field))

    # Pagination
    offset = (page - 1) * page_size
    records = query.offset(offset).limit(page_size).all()

    items: List[ProjectAssignmentResponse] = [
        ProjectAssignmentResponse(
            project_employee_id=pe.project_employee_id,
            project_id=pe.project_id,
            project_name=proj_name,
            emp_id=pe.emp_id,
            employee_name=emp_name,
            from_date=pe.from_date,
            to_date=pe.to_date,
            is_active=(pe.to_date is None),
        )
        for pe, proj_name, emp_name in records
    ]

    return PaginatedResponse[ProjectAssignmentResponse](
        data=items,
        pagination=PaginationMetadata(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
        ),
    )
