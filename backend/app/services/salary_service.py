"""
Salary Service Layer.
Handles database queries, filtering, sorting, pagination, and data transformation for Salaries.
"""

from typing import Optional, List
from decimal import Decimal
import math
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc

from app.models.salary import Salary
from app.models.employee import Employee
from app.schemas.salary import SalaryListItem
from app.schemas.common import PaginationMetadata, PaginatedResponse
from app.utils.exceptions import ValidationError

SORTABLE_SALARY_FIELDS = {
    "salary_id": Salary.salary_id,
    "salary_amount": Salary.salary_amount,
    "from_date": Salary.from_date,
    "emp_id": Salary.emp_id,
}


def get_salaries(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    min_salary: Optional[Decimal] = None,
    max_salary: Optional[Decimal] = None,
    emp_id: Optional[int] = None,
    is_current: Optional[bool] = None,
    sort_by: str = "salary_id",
    sort_order: str = "asc",
) -> PaginatedResponse[SalaryListItem]:
    """Retrieve paginated and filtered list of salary records with validation and employee details."""
    if page < 1:
        raise ValidationError("Page number must be at least 1.", code="INVALID_PAGINATION")
    if page_size < 1 or page_size > 100:
        raise ValidationError("Page size must be between 1 and 100.", code="INVALID_PAGINATION")

    # Salary value validations
    if min_salary is not None and min_salary < 0:
        raise ValidationError("Minimum salary cannot be negative.", code="INVALID_SALARY_FILTER")
    if max_salary is not None and max_salary < 0:
        raise ValidationError("Maximum salary cannot be negative.", code="INVALID_SALARY_FILTER")
    if min_salary is not None and max_salary is not None and min_salary > max_salary:
        raise ValidationError(
            f"Minimum salary ({min_salary}) cannot exceed maximum salary ({max_salary}).",
            code="INVALID_SALARY_RANGE",
        )

    sort_field = SORTABLE_SALARY_FIELDS.get(sort_by.lower())
    if not sort_field:
        allowed = ", ".join(SORTABLE_SALARY_FIELDS.keys())
        raise ValidationError(
            f"Invalid sort field '{sort_by}'. Allowed fields: {allowed}",
            code="INVALID_SORT_FIELD",
        )

    # Base query joined with Employee
    query = db.query(Salary, Employee.name.label("employee_name")).join(
        Employee, Salary.emp_id == Employee.emp_id
    )

    # Filter: emp_id
    if emp_id is not None:
        query = query.filter(Salary.emp_id == emp_id)

    # Filter: is_current
    if is_current is not None:
        if is_current:
            query = query.filter(Salary.to_date.is_(None))
        else:
            query = query.filter(Salary.to_date.isnot(None))

    # Filter: min_salary
    if min_salary is not None:
        query = query.filter(Salary.salary_amount >= min_salary)

    # Filter: max_salary
    if max_salary is not None:
        query = query.filter(Salary.salary_amount <= max_salary)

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

    items: List[SalaryListItem] = [
        SalaryListItem(
            salary_id=sal.salary_id,
            emp_id=sal.emp_id,
            salary_amount=sal.salary_amount,
            from_date=sal.from_date,
            to_date=sal.to_date,
            is_current=(sal.to_date is None),
            employee_name=emp_name,
        )
        for sal, emp_name in records
    ]

    return PaginatedResponse[SalaryListItem](
        data=items,
        pagination=PaginationMetadata(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
        ),
    )
