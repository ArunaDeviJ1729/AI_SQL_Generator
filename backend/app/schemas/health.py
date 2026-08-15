"""
Health Check Pydantic Schemas.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field("ok", description="Service status ('ok')")
    service: str = Field("AI SQL Assistant API", description="Service name")
    version: str = Field("1.0.0", description="API version")
    openai_configured: bool = Field(False, description="Whether OpenAI integration is configured")


class DatabaseHealthResponse(BaseModel):
    status: str = Field(..., description="Database status: 'ok' or 'unhealthy'")
    database: str = Field(..., description="Database name")
    host: str = Field(..., description="Database host")
    port: int = Field(..., description="Database port")
    tables_found: int = Field(..., description="Count of core tables found")
    tables: List[str] = Field(default_factory=list, description="List of detected tables")
    message: str = Field(..., description="Status summary message")
    error: Optional[str] = Field(None, description="Error message if unhealthy")
