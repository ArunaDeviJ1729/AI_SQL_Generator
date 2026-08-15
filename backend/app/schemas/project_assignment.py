"""
Project Assignment Pydantic Schemas.
"""

from typing import Optional
from datetime import date
from pydantic import BaseModel, ConfigDict, Field


class ProjectAssignmentResponse(BaseModel):
    project_employee_id: int
    project_id: int
    project_name: str
    emp_id: int
    employee_name: str
    from_date: date
    to_date: Optional[date] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
