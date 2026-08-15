"""
Project API Endpoints.
Provides paginated project listing, active/inactive filtering, search, and assigned team members view.
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Path, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.project import ProjectListItem, ProjectDetail
from app.schemas.common import PaginatedResponse, ErrorResponse
from app.services.project_service import get_projects, get_project_by_id

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse[ProjectListItem],
    status_code=status.HTTP_200_OK,
    summary="List Projects",
    description="Retrieve a paginated list of projects with project name search and active status filtering.",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid query parameters"},
    },
)
def list_projects(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page (max 100)"),
    search: Optional[str] = Query(None, description="Search project name (case-insensitive substring)"),
    is_active: Optional[bool] = Query(None, description="Filter for currently active (true) or completed (false) projects"),
    sort_by: str = Query("project_id", description="Sortable field: project_id, project_name, from_date, to_date"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order: asc or desc"),
    db: Session = Depends(get_db),
) -> PaginatedResponse[ProjectListItem]:
    return get_projects(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        is_active=is_active,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get(
    "/{project_id}",
    response_model=ProjectDetail,
    status_code=status.HTTP_200_OK,
    summary="Get Project Detail",
    description="Retrieve detailed project information and the roster of all assigned team members.",
    responses={
        404: {"model": ErrorResponse, "description": "Project not found"},
    },
)
def get_project(
    project_id: int = Path(..., ge=1, description="Unique Project ID"),
    db: Session = Depends(get_db),
) -> ProjectDetail:
    return get_project_by_id(db=db, project_id=project_id)
