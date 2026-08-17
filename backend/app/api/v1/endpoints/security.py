"""
Security, Table-Level Permissions & RBAC Endpoint.
Manages allowed/blocked table access boundaries, query safety limits,
and multi-tenant role definitions.
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter()

# In-memory security settings state
SECURITY_CONFIG = {
    "allowed_tables": ["employees", "address", "salary", "projects", "project_employee"],
    "blocked_tables": ["passwords", "audit_secrets", "api_tokens", "credit_cards", "system_logs"],
    "max_query_limit": 100,
    "query_timeout_seconds": 15,
    "read_only_enforced": True,
    "ast_validator_active": True,
    "session_readonly_active": True,
    "forbidden_keywords_count": 33,
}

ROLES_DEFINITION = [
    {
        "role": "Owner",
        "description": "Full platform management, org administration, database credentials, billing & security.",
        "badge_color": "purple",
        "permissions": [
            "Create & Delete Projects",
            "Configure Database Credentials",
            "Manage Table-Level Permissions",
            "Configure AI Models & Temperatures",
            "View Full Audit Logs & Monitoring",
            "Execute Natural Language Queries",
            "Invite & Manage Team Members",
        ],
    },
    {
        "role": "Admin",
        "description": "Project manager and team administrator. Can manage databases and view company analytics.",
        "badge_color": "blue",
        "permissions": [
            "Manage Assigned Projects",
            "Update Database Connection Config",
            "Configure Table Access Permissions",
            "View Observability Dashboard",
            "Execute Natural Language Queries",
            "Export Full Analytics Reports",
        ],
    },
    {
        "role": "Analyst",
        "description": "Data analyst and power user. Can ask AI questions, execute queries, and generate charts.",
        "badge_color": "emerald",
        "permissions": [
            "Ask Natural Language Questions",
            "Execute Read-Only SQL Queries",
            "Inspect Allowed Database Schemas",
            "Create & Export Charts / Tables",
            "View Project Query History",
        ],
    },
    {
        "role": "Viewer",
        "description": "Read-only business stakeholder. Can view dashboards, charts, and query results.",
        "badge_color": "slate",
        "permissions": [
            "Ask Basic Questions in Chat",
            "View Results & Summaries",
            "View Visual Charts & Tables",
        ],
    },
]


class UpdatePermissionsRequest(BaseModel):
    allowed_tables: Optional[List[str]] = None
    blocked_tables: Optional[List[str]] = None
    max_query_limit: Optional[int] = None
    query_timeout_seconds: Optional[int] = None


@router.get("/permissions", summary="Get active security & table permissions")
def get_security_permissions() -> Dict[str, Any]:
    """Returns the current table-level permission boundaries and safety limits."""
    return {
        "status": "active",
        "config": SECURITY_CONFIG,
    }


@router.post("/permissions", summary="Update table permissions & limits")
def update_security_permissions(req: UpdatePermissionsRequest) -> Dict[str, Any]:
    """Updates table-level access rules and query limits."""
    if req.allowed_tables is not None:
        SECURITY_CONFIG["allowed_tables"] = req.allowed_tables
    if req.blocked_tables is not None:
        SECURITY_CONFIG["blocked_tables"] = req.blocked_tables
    if req.max_query_limit is not None:
        SECURITY_CONFIG["max_query_limit"] = max(10, min(1000, req.max_query_limit))
    if req.query_timeout_seconds is not None:
        SECURITY_CONFIG["query_timeout_seconds"] = max(1, min(120, req.query_timeout_seconds))

    return {
        "status": "updated",
        "message": "Security and permission boundaries updated successfully.",
        "config": SECURITY_CONFIG,
    }


@router.get("/roles", summary="Get RBAC role hierarchy definitions")
def get_rbac_roles() -> Dict[str, Any]:
    """Returns the role definitions and capabilities matrix."""
    return {
        "roles": ROLES_DEFINITION,
    }
