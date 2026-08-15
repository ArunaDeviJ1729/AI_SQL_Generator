"""
AI & LLM Service Endpoints.

Provides diagnostic AI testing and natural-language SQL endpoints.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.schemas.ai import AITestRequest, AITestResponse
from app.services.ai_sql_service import ai_sql_service
from app.services.openai_service import openai_service


router = APIRouter(
    prefix="/ai",
    tags=["AI & LLM Services"],
)


@router.post(
    "/test",
    response_model=AITestResponse,
    status_code=status.HTTP_200_OK,
    summary="Test Groq API Communication",
)
def test_ai_connection(
    request: AITestRequest,
) -> AITestResponse:

    result = openai_service.generate_response(
        prompt=request.prompt
    )

    return AITestResponse(
        success=True,
        response=result,
        model=settings.GROQ_MODEL,
    )


@router.post(
    "/sql",
    status_code=status.HTTP_200_OK,
    summary="Ask a Natural Language SQL Question",
    description=(
        "Converts a natural-language question into a safe SQL query, "
        "executes it against PostgreSQL, and returns the results."
    ),
)
def ask_sql(
    request: AITestRequest,
    db: Session = Depends(get_db),
):
    """
    Convert natural language to SQL and execute it.
    """

    return ai_sql_service.ask(
        db=db,
        question=request.prompt,
    )