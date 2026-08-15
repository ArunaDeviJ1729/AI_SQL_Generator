"""
Base model registry importing all SQLAlchemy models for Alembic/metadata visibility.
"""

from app.db.session import Base
from app.models.employee import Employee
from app.models.address import Address
from app.models.salary import Salary
from app.models.project import Project
from app.models.project_employee import ProjectEmployee

__all__ = ["Base", "Employee", "Address", "Salary", "Project", "ProjectEmployee"]
