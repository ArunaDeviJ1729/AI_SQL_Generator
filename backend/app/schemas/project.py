"""
Project Pydantic Schemas.
"""

from typing import List, Optional
from datetime import date
from pydantic import BaseModel, ConfigDict, Field


class ProjectBase(BaseModel):
    project_name: str
    from_date: date
    to_date: Optional[date] = None


class ProjectResponse(ProjectBase):
    project_id: int
    is_active: bool = Field(..., description="True if project is currently active")

    model_config = ConfigDict(from_attributes=True)


class ProjectListItem(ProjectResponse):
    assigned_employees_count: int = Field(0, description="Number of assigned employees")


class ProjectEmployeeMember(BaseModel):
    project_employee_id: int
    emp_id: int
    employee_name: str
    qualification: Optional[str] = None
    from_date: date
    to_date: Optional[date] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class ProjectDetail(ProjectResponse):
    assigned_employees: List[ProjectEmployeeMember] = Field(default_factory=list)
