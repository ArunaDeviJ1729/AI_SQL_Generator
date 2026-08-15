"""
Salary Pydantic Schemas.
"""

from typing import Optional
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class SalaryBase(BaseModel):
    salary_amount: Decimal = Field(..., gt=0, description="Salary amount in INR")
    from_date: date
    to_date: Optional[date] = None


class SalaryResponse(SalaryBase):
    salary_id: int
    emp_id: int
    is_current: bool = Field(False, description="True if this is the active salary record")

    model_config = ConfigDict(from_attributes=True)


class SalaryListItem(SalaryResponse):
    employee_name: Optional[str] = Field(None, description="Employee full name")
