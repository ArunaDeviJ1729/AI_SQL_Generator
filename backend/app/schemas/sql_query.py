"""
SQL Query Pydantic Schemas for AI SQL Assistant.
Defines request and response interfaces for natural language to SQL operations.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class NaturalLanguageQueryRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        description="Natural language question to convert into SQL",
        examples=["Who has salary above 25000?", "Show the top 1 city with highest salary"],
    )


class QueryColumnMetadata(BaseModel):
    name: str
    type: str


class QueryExecutionResult(BaseModel):
    columns: List[str]
    rows: List[Dict[str, Any]]
    row_count: int
    execution_time_ms: float


class NaturalLanguageQueryResponse(BaseModel):
    prompt: str
    generated_sql: str
    explanation: Optional[str] = None
    is_safe: bool = True
    result: Optional[QueryExecutionResult] = None
    error: Optional[str] = None
