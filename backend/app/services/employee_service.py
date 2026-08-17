"""
Employee Service Layer.
Handles database queries, filtering, sorting, pagination, and data transformation for Employees.
"""

from typing import Optional, List, Tuple
from decimal import Decimal
import math
from sqlalchemy.orm import Session
from sqlalchemy import func, select, desc, asc

from app.models.employee import Employee
from app.models.address import Address
from app.models.salary import Salary
from app.models.project import Project
from app.models.project_employee import ProjectEmployee
from app.schemas.employee import (
    EmployeeListItem,
    EmployeeDetail,
    EmployeeProjectAllocation,
)
from app.schemas.address import AddressResponse
from app.schemas.salary import SalaryResponse
from app.schemas.common import PaginationMetadata, PaginatedResponse
from app.utils.exceptions import NotFoundError, ValidationError

SORTABLE_EMPLOYEE_FIELDS = {
    "emp_id": Employee.emp_id,
    "name": Employee.name,
    "age": Employee.age,
    "experience": Employee.experience,
    "date_of_birth": Employee.date_of_birth,
}



def get_employees(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    search: Optional[str] = None,
    city: Optional[str] = None,
    sort_by: str = "emp_id",
    sort_order: str = "asc",
) -> PaginatedResponse[EmployeeListItem]:
    """Retrieve paginated and filtered list of employees with city and active salary."""
    if page < 1:
        raise ValidationError("Page number must be at least 1.", code="INVALID_PAGINATION")
    if page_size < 1 or page_size > 100:
        raise ValidationError("Page size must be between 1 and 100.", code="INVALID_PAGINATION")

    sort_field = SORTABLE_EMPLOYEE_FIELDS.get(sort_by.lower())
    if not sort_field:
        allowed = ", ".join(SORTABLE_EMPLOYEE_FIELDS.keys())
        raise ValidationError(
            f"Invalid sort field '{sort_by}'. Allowed fields: {allowed}",
            code="INVALID_SORT_FIELD",
        )

    # Base query for employees
    query = db.query(Employee)

    # Search filter (name)
    if search and search.strip():
        search_pattern = f"%{search.strip()}%"
        query = query.filter(Employee.name.ilike(search_pattern))

    # City filter
    if city and city.strip():
        city_clean = city.strip()
        query = query.join(Address, Employee.emp_id == Address.emp_id).filter(
            Address.city.ilike(city_clean)
        )

    total = query.count()
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    # Apply sorting
    if sort_order.lower() == "desc":
        query = query.order_by(desc(sort_field))
    else:
        query = query.order_by(asc(sort_field))

    # Pagination offset & limit
    offset = (page - 1) * page_size
    employees = query.offset(offset).limit(page_size).all()

    # Enrich with primary address and current active salary
    items: List[EmployeeListItem] = []
    for emp in employees:
        # Find primary city
        primary_addr = db.query(Address.city).filter(Address.emp_id == emp.emp_id).first()
        city_name = primary_addr[0] if primary_addr else None

        # Find current salary (to_date IS NULL)
        current_sal = (
            db.query(Salary.salary_amount)
            .filter(Salary.emp_id == emp.emp_id, Salary.to_date.is_(None))
            .first()
        )
        # Fallback to latest salary if no active record
        if not current_sal:
            current_sal = (
                db.query(Salary.salary_amount)
                .filter(Salary.emp_id == emp.emp_id)
                .order_by(desc(Salary.from_date))
                .first()
            )
        salary_val = current_sal[0] if current_sal else None

        items.append(
            EmployeeListItem(
                emp_id=emp.emp_id,
                name=emp.name,
                age=emp.age,
                date_of_birth=emp.date_of_birth,
                qualification=emp.qualification,
                experience=emp.experience,
                mobile_no=emp.mobile_no,
                city=city_name,
                current_salary=salary_val,
            )
        )

    return PaginatedResponse[EmployeeListItem](
        data=items,
        pagination=PaginationMetadata(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
        ),
    )


def get_employee_by_id(db: Session, emp_id: int) -> EmployeeDetail:
    """Retrieve full employee details including addresses, salary history, and project allocations."""
    emp = db.query(Employee).filter(Employee.emp_id == emp_id).first()
    if not emp:
        raise NotFoundError("Employee", emp_id)

    # Addresses
    addresses = (
        db.query(Address)
        .filter(Address.emp_id == emp_id)
        .order_by(Address.address_id)
        .all()
    )
    address_responses = [AddressResponse.model_validate(a) for a in addresses]

    # Salaries (ordered newest first)
    salaries = (
        db.query(Salary)
        .filter(Salary.emp_id == emp_id)
        .order_by(desc(Salary.from_date))
        .all()
    )
    salary_responses = [
        SalaryResponse(
            salary_id=s.salary_id,
            emp_id=s.emp_id,
            salary_amount=s.salary_amount,
            from_date=s.from_date,
            to_date=s.to_date,
            is_current=(s.to_date is None),
        )
        for s in salaries
    ]

    # Project allocations
    allocations = (
        db.query(
            ProjectEmployee.project_employee_id,
            ProjectEmployee.project_id,
            Project.project_name,
            ProjectEmployee.from_date,
            ProjectEmployee.to_date,
        )
        .join(Project, ProjectEmployee.project_id == Project.project_id)
        .filter(ProjectEmployee.emp_id == emp_id)
        .order_by(desc(ProjectEmployee.from_date))
        .all()
    )

    project_items = [
        EmployeeProjectAllocation(
            project_employee_id=row.project_employee_id,
            project_id=row.project_id,
            project_name=row.project_name,
            from_date=row.from_date,
            to_date=row.to_date,
            is_active=(row.to_date is None),
        )
        for row in allocations
    ]

    return EmployeeDetail(
        emp_id=emp.emp_id,
        name=emp.name,
        age=emp.age,
        date_of_birth=emp.date_of_birth,
        qualification=emp.qualification,
        experience=emp.experience,
        mobile_no=emp.mobile_no,
        addresses=address_responses,
        salaries=salary_responses,
        projects=project_items,
    )

