"""
Project Service Layer.
Handles database queries, filtering, sorting, pagination, and data transformation for Projects.
"""

from typing import Optional, List
import math
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc

from app.models.project import Project
from app.models.project_employee import ProjectEmployee
from app.models.employee import Employee
from app.schemas.project import (
    ProjectListItem,
    ProjectDetail,
    ProjectEmployeeMember,
)
from app.schemas.common import PaginationMetadata, PaginatedResponse
from app.utils.exceptions import NotFoundError, ValidationError

SORTABLE_PROJECT_FIELDS = {
    "project_id": Project.project_id,
    "project_name": Project.project_name,
    "from_date": Project.from_date,
    "to_date": Project.to_date,
}


def get_projects(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    sort_by: str = "project_id",
    sort_order: str = "asc",
) -> PaginatedResponse[ProjectListItem]:
    """Retrieve paginated and filtered list of projects with member counts and active status."""
    if page < 1:
        raise ValidationError("Page number must be at least 1.", code="INVALID_PAGINATION")
    if page_size < 1 or page_size > 100:
        raise ValidationError("Page size must be between 1 and 100.", code="INVALID_PAGINATION")

    sort_field = SORTABLE_PROJECT_FIELDS.get(sort_by.lower())
    if not sort_field:
        allowed = ", ".join(SORTABLE_PROJECT_FIELDS.keys())
        raise ValidationError(
            f"Invalid sort field '{sort_by}'. Allowed fields: {allowed}",
            code="INVALID_SORT_FIELD",
        )

    query = db.query(Project)

    # Search filter (name)
    if search and search.strip():
        search_pattern = f"%{search.strip()}%"
        query = query.filter(Project.project_name.ilike(search_pattern))

    # Active status filter
    if is_active is not None:
        if is_active:
            query = query.filter(Project.to_date.is_(None))
        else:
            query = query.filter(Project.to_date.isnot(None))

    total = query.count()
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    # Sorting
    if sort_order.lower() == "desc":
        query = query.order_by(desc(sort_field))
    else:
        query = query.order_by(asc(sort_field))

    # Pagination
    offset = (page - 1) * page_size
    projects = query.offset(offset).limit(page_size).all()

    # Enrich with employee count
    items: List[ProjectListItem] = []
    for proj in projects:
        count = (
            db.query(func.count(ProjectEmployee.project_employee_id))
            .filter(ProjectEmployee.project_id == proj.project_id)
            .scalar()
            or 0
        )
        items.append(
            ProjectListItem(
                project_id=proj.project_id,
                project_name=proj.project_name,
                from_date=proj.from_date,
                to_date=proj.to_date,
                is_active=(proj.to_date is None),
                assigned_employees_count=count,
            )
        )

    return PaginatedResponse[ProjectListItem](
        data=items,
        pagination=PaginationMetadata(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
        ),
    )


def get_project_by_id(db: Session, project_id: int) -> ProjectDetail:
    """Retrieve project details and assigned team members."""
    proj = db.query(Project).filter(Project.project_id == project_id).first()
    if not proj:
        raise NotFoundError("Project", project_id)

    # Fetch assigned employees
    allocations = (
        db.query(
            ProjectEmployee.project_employee_id,
            ProjectEmployee.emp_id,
            Employee.name.label("employee_name"),
            Employee.qualification,
            ProjectEmployee.from_date,
            ProjectEmployee.to_date,
        )
        .join(Employee, ProjectEmployee.emp_id == Employee.emp_id)
        .filter(ProjectEmployee.project_id == project_id)
        .order_by(desc(ProjectEmployee.from_date))
        .all()
    )

    members = [
        ProjectEmployeeMember(
            project_employee_id=row.project_employee_id,
            emp_id=row.emp_id,
            employee_name=row.employee_name,
            qualification=row.qualification,
            from_date=row.from_date,
            to_date=row.to_date,
            is_active=(row.to_date is None),
        )
        for row in allocations
    ]

    return ProjectDetail(
        project_id=proj.project_id,
        project_name=proj.project_name,
        from_date=proj.from_date,
        to_date=proj.to_date,
        is_active=(proj.to_date is None),
        assigned_employees=members,
    )
