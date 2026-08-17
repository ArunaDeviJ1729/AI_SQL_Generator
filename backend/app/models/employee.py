"""
Employee SQLAlchemy Model.
Maps to the 'employees' table.
"""

from sqlalchemy import Column, Integer, String, Date, Numeric
from sqlalchemy.orm import relationship
from app.db.session import Base


class Employee(Base):
    __tablename__ = "employees"

    emp_id = Column("emp_id", Integer, primary_key=True, index=True, autoincrement=True)
    name = Column("name", String(100), nullable=False, index=True)
    age = Column("age", Integer, nullable=True, index=True)
    date_of_birth = Column("date_of_birth", Date, nullable=False)
    qualification = Column("qualification", String(150), nullable=True)
    experience = Column("experience", Numeric(4, 1), default=0.0, nullable=True)
    mobile_no = Column("mobile_no", String(20), nullable=True)


    # Relationships
    addresses = relationship("Address", back_populates="employee", cascade="all, delete-orphan")
    salaries = relationship("Salary", back_populates="employee", cascade="all, delete-orphan")
    project_assignments = relationship("ProjectEmployee", back_populates="employee", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Employee(emp_id={self.emp_id}, name='{self.name}', qualification='{self.qualification}')>"
