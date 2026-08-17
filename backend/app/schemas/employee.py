"""
Employee Pydantic Schemas.
"""

from typing import List, Optional
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.address import AddressResponse
from app.schemas.salary import SalaryResponse


class EmployeeBase(BaseModel):
    name: str
    age: Optional[int] = Field(None, description="Employee age in years")
    date_of_birth: date
    qualification: Optional[str] = None
    experience: Optional[Decimal] = Decimal("0.0")
    mobile_no: Optional[str] = None



class EmployeeListItem(EmployeeBase):
    emp_id: int
    city: Optional[str] = Field(None, description="Primary residence city")
    current_salary: Optional[Decimal] = Field(None, description="Current active salary amount")

    model_config = ConfigDict(from_attributes=True)


class EmployeeProjectAllocation(BaseModel):
    project_employee_id: int
    project_id: int
    project_name: str
    from_date: date
    to_date: Optional[date] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class EmployeeDetail(EmployeeBase):
    emp_id: int
    addresses: List[AddressResponse] = Field(default_factory=list)
    salaries: List[SalaryResponse] = Field(default_factory=list)
    projects: List[EmployeeProjectAllocation] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
