"""
Address SQLAlchemy Model.
Maps to the 'address' table.
"""

from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base


class Address(Base):
    __tablename__ = "address"

    address_id = Column("address_id", Integer, primary_key=True, index=True, autoincrement=True)
    emp_id = Column(
        "emp_id",
        Integer,
        ForeignKey("employees.emp_id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    city = Column("city", String(100), nullable=False, index=True)
    state = Column("state", String(100), nullable=False)
    country = Column("country", String(100), nullable=False, default="India")

    # Relationships
    employee = relationship("Employee", back_populates="addresses")

    def __repr__(self):
        return f"<Address(address_id={self.address_id}, emp_id={self.emp_id}, city='{self.city}')>"
