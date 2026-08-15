"""
Project SQLAlchemy Model.
Maps to the 'projects' table.
"""

from sqlalchemy import Column, Integer, String, Date, CheckConstraint
from sqlalchemy.orm import relationship
from app.db.session import Base


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint("to_date IS NULL OR to_date >= from_date", name="chk_project_dates"),
    )

    project_id = Column("project_id", Integer, primary_key=True, index=True, autoincrement=True)
    project_name = Column("project_name", String(150), nullable=False, unique=True, index=True)
    from_date = Column("from_date", Date, nullable=False, index=True)
    to_date = Column("to_date", Date, nullable=True)

    # Relationships
    project_assignments = relationship("ProjectEmployee", back_populates="project", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Project(project_id={self.project_id}, project_name='{self.project_name}')>"
