"""
ProjectEmployee Association SQLAlchemy Model.
Maps to the 'project_employee' table.
"""

from sqlalchemy import Column, Integer, Date, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from app.db.session import Base


class ProjectEmployee(Base):
    __tablename__ = "project_employee"
    __table_args__ = (
        CheckConstraint("to_date IS NULL OR to_date >= from_date", name="chk_project_employee_dates"),
    )

    project_employee_id = Column("project_employee_id", Integer, primary_key=True, index=True, autoincrement=True)
    project_id = Column(
        "project_id",
        Integer,
        ForeignKey("projects.project_id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    emp_id = Column(
        "emp_id",
        Integer,
        ForeignKey("employees.emp_id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    from_date = Column("from_date", Date, nullable=False)
    to_date = Column("to_date", Date, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="project_assignments")
    employee = relationship("Employee", back_populates="project_assignments")

    def __repr__(self):
        return f"<ProjectEmployee(id={self.project_employee_id}, project_id={self.project_id}, emp_id={self.emp_id})>"
