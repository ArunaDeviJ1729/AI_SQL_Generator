"""
API Dependencies for FastAPI routing.
"""

from typing import Generator
from sqlalchemy.orm import Session
from app.db.session import get_db

# Re-export common dependencies
__all__ = ["get_db"]
