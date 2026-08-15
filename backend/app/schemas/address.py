"""
Address Pydantic Schemas.
"""

from typing import Optional
from pydantic import BaseModel, ConfigDict


class AddressBase(BaseModel):
    city: str
    state: str
    country: str = "India"


class AddressResponse(AddressBase):
    address_id: int
    emp_id: int

    model_config = ConfigDict(from_attributes=True)
