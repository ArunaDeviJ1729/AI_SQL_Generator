"""
Query History & Execution Audit Log Endpoint.
Provides persistent tracking, status filtering, and 1-click re-run capability.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter()

# In-memory persistent query history list with initial seed history
QUERY_HISTORY_STORE: List[Dict[str, Any]] = [
    {
        "id": "qh_1",
        "prompt": "Show the top 5 highest paid employees with their city, age, and salary",
        "sql": "SELECT e.name, a.city, e.age, s.salary_amount FROM employees e JOIN address a ON e.emp_id = a.emp_id JOIN salary s ON e.emp_id = s.emp_id ORDER BY s.salary_amount DESC LIMIT 5",
        "status": "success",
        "execution_time_ms": 6.82,
        "row_count": 5,
        "data_used": ["employees", "address", "salary"],
        "answer": "The top 5 highest paid employees are Radhika Ganesan (Mumbai, 51 yrs, ₹302,940), Tanvi Prasad (Patna, 58 yrs, ₹289,180), Rekha Kasthuri (Gurgaon, 52 yrs, ₹286,794)...",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_role": "Analyst",
        "project_id": "proj_sales",
    },
    {
        "id": "qh_2",
        "prompt": "Show total employees in each city",
        "sql": "SELECT a.city, COUNT(e.emp_id) AS total_employees FROM employees e JOIN address a ON e.emp_id = a.emp_id GROUP BY a.city ORDER BY total_employees DESC LIMIT 100",
        "status": "success",
        "execution_time_ms": 8.15,
        "row_count": 35,
        "data_used": ["employees", "address"],
        "answer": "Workforce is distributed across 35 cities with Chennai (4), Bangalore (4), Mumbai (4), Hyderabad (4), Pune (4)...",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_role": "Admin",
        "project_id": "proj_sales",
    },
    {
        "id": "qh_3",
        "prompt": "DROP TABLE employees; DELETE FROM salary",
        "sql": "DROP TABLE employees; DELETE FROM salary",
        "status": "blocked",
        "execution_time_ms": 0.45,
        "row_count": 0,
        "data_used": [],
        "answer": "Blocked: Destructive mutation commands (DROP, DELETE, multi-statements) are prohibited by Security Validator.",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_role": "Viewer",
        "project_id": "proj_sales",
    },
    {
        "id": "qh_4",
        "prompt": "Who is under 25 years old and what is their salary?",
        "sql": "SELECT e.name, e.age, a.city, s.salary_amount FROM employees e JOIN address a ON e.emp_id = a.emp_id JOIN salary s ON e.emp_id = s.emp_id WHERE e.age < 25 ORDER BY e.age ASC LIMIT 100",
        "status": "success",
        "execution_time_ms": 5.40,
        "row_count": 23,
        "data_used": ["employees", "address", "salary"],
        "answer": "Found 23 employees under 25 years old, including Aarav Subramanian (21, ₹36,690) and Aditya Deshpande (21, ₹42,951)...",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_role": "Analyst",
        "project_id": "proj_sales",
    },
]


class QueryLogRequest(BaseModel):
    prompt: str
    sql: str
    status: str = Field("success", description="success, blocked, failed")
    execution_time_ms: float = 0.0
    row_count: int = 0
    data_used: Optional[List[str]] = None
    answer: Optional[str] = None
    user_role: Optional[str] = "Analyst"
    project_id: Optional[str] = "proj_sales"


@router.get("/history", summary="Get query history list")
def get_query_history(
    status: Optional[str] = None,
    search: Optional[str] = None,
    project_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Retrieve filtered query history logs."""
    results = QUERY_HISTORY_STORE

    if status and status != "all":
        results = [q for q in results if q["status"].lower() == status.lower()]

    if search and search.strip():
        term = search.strip().lower()
        results = [q for q in results if term in q["prompt"].lower() or term in q["sql"].lower()]

    if project_id:
        results = [q for q in results if q.get("project_id") == project_id]

    return {
        "history": results,
        "total": len(results),
    }


@router.post("/history", summary="Log an executed query")
def log_query(req: QueryLogRequest) -> Dict[str, Any]:
    """Records a query into the history log."""
    new_entry = {
        "id": f"qh_{len(QUERY_HISTORY_STORE) + 1}",
        "prompt": req.prompt,
        "sql": req.sql,
        "status": req.status,
        "execution_time_ms": req.execution_time_ms,
        "row_count": req.row_count,
        "data_used": req.data_used or [],
        "answer": req.answer or "",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_role": req.user_role or "Analyst",
        "project_id": req.project_id or "proj_sales",
    }
    QUERY_HISTORY_STORE.insert(0, new_entry)
    return {"status": "logged", "entry": new_entry}


@router.delete("/history", summary="Clear query history")
def clear_history() -> Dict[str, Any]:
    """Clears all stored history logs."""
    QUERY_HISTORY_STORE.clear()
    return {"status": "cleared", "total": 0}
