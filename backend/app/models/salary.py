"""
Salary SQLAlchemy Model.
Maps to the 'salary' table.
"""

from sqlalchemy import Column, Integer, Numeric, Date, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from app.db.session import Base


class Salary(Base):
    __tablename__ = "salary"
    __table_args__ = (
        CheckConstraint("salary_amount > 0", name="chk_salary_amount_positive"),
        CheckConstraint("to_date IS NULL OR to_date >= from_date", name="chk_salary_dates"),
    )

    salary_id = Column("salary_id", Integer, primary_key=True, index=True, autoincrement=True)
    emp_id = Column(
        "emp_id",
        Integer,
        ForeignKey("employees.emp_id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    salary_amount = Column("salary_amount", Numeric(12, 2), nullable=False, index=True)
    from_date = Column("from_date", Date, nullable=False, index=True)
    to_date = Column("to_date", Date, nullable=True)

    # Relationships
    employee = relationship("Employee", back_populates="salaries")

    def __repr__(self):
        return f"<Salary(salary_id={self.salary_id}, emp_id={self.emp_id}, amount={self.salary_amount})>"
