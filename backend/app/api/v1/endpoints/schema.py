"""
Schema Explorer & Data Browser Endpoint.
Provides deep introspection of database tables, columns, data types,
primary keys, foreign keys, relationships, row counts, and full data browsing.
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import inspect, text
from app.db.session import get_db

router = APIRouter()


@router.get("/detailed", summary="Get detailed database schema with table stats and relationships")
def get_detailed_schema(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Inspects all tables, columns, keys, foreign relationships, row counts, and previews."""
    bind = db.get_bind()
    inspector = inspect(bind)
    table_names = inspector.get_table_names()

    tables_detail = []
    all_relationships = []

    for table in table_names:
        # Columns
        raw_columns = inspector.get_columns(table)
        pk_constraint = inspector.get_pk_constraint(table)
        pk_cols = set(pk_constraint.get("constrained_columns", []))

        cols_detail = []
        for col in raw_columns:
            cols_detail.append({
                "name": col["name"],
                "type": str(col["type"]),
                "nullable": col.get("nullable", True),
                "is_pk": col["name"] in pk_cols,
                "default": str(col.get("default", "")) if col.get("default") is not None else None,
            })

        # Foreign Keys
        foreign_keys = inspector.get_foreign_keys(table)
        fk_list = []
        for fk in foreign_keys:
            fk_info = {
                "constrained_columns": fk.get("constrained_columns", []),
                "referred_table": fk.get("referred_table"),
                "referred_columns": fk.get("referred_columns", []),
            }
            fk_list.append(fk_info)
            if fk.get("referred_table"):
                all_relationships.append({
                    "from_table": table,
                    "from_column": fk.get("constrained_columns", [""])[0] if fk.get("constrained_columns") else "",
                    "to_table": fk.get("referred_table"),
                    "to_column": fk.get("referred_columns", [""])[0] if fk.get("referred_columns") else "",
                    "description": f"{table}.{fk.get('constrained_columns', [''])[0]} → {fk.get('referred_table')}.{fk.get('referred_columns', [''])[0]}",
                })

        # Row count
        try:
            row_count = db.execute(text(f'SELECT COUNT(*) FROM "{table}"')).scalar() or 0
        except Exception:
            try:
                row_count = db.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar() or 0
            except Exception:
                row_count = 0

        # Sample rows (up to 4)
        sample_rows = []
        try:
            sample_result = db.execute(text(f'SELECT * FROM "{table}" LIMIT 4'))
            sample_rows = [dict(r) for r in sample_result.mappings().all()]
        except Exception:
            try:
                sample_result = db.execute(text(f"SELECT * FROM {table} LIMIT 4"))
                sample_rows = [dict(r) for r in sample_result.mappings().all()]
            except Exception:
                sample_rows = []

        tables_detail.append({
            "name": table,
            "row_count": row_count,
            "columns": cols_detail,
            "foreign_keys": fk_list,
            "sample_rows": sample_rows,
        })

    return {
        "database": bind.dialect.name.upper(),
        "total_tables": len(table_names),
        "tables": tables_detail,
        "relationships": all_relationships,
    }


@router.get("/master-dataset", summary="Get master unified dataset of all employees with full relations")
def get_master_dataset(
    db: Session = Depends(get_db),
    search: Optional[str] = Query(None, description="Search by name, city, qualification, or project"),
    city: Optional[str] = Query(None, description="Filter by city"),
    limit: int = Query(200, ge=1, le=500),
) -> Dict[str, Any]:
    """Returns the unified master view joining employees, address, salary, and active projects."""
    query = """
        SELECT 
            e.emp_id,
            e.name,
            e.age,
            e.date_of_birth,
            e.qualification,
            e.experience,
            e.mobile_no,
            a.city,
            a.state,
            a.country,
            s.salary_amount AS current_salary,
            p.project_name AS active_project
        FROM employees e
        LEFT JOIN address a ON e.emp_id = a.emp_id
        LEFT JOIN salary s ON e.emp_id = s.emp_id AND s.to_date IS NULL
        LEFT JOIN project_employee pe ON e.emp_id = pe.emp_id AND pe.to_date IS NULL
        LEFT JOIN projects p ON pe.project_id = p.project_id
        WHERE 1=1
    """
    params = {}
    if search and search.strip():
        term = f"%{search.strip()}%"
        query += """ AND (
            e.name ILIKE :term OR 
            a.city ILIKE :term OR 
            e.qualification ILIKE :term OR 
            p.project_name ILIKE :term OR
            e.mobile_no ILIKE :term
        )"""
        params["term"] = term

    if city and city.strip():
        query += " AND a.city ILIKE :city"
        params["city"] = f"%{city.strip()}%"

    query += " ORDER BY e.emp_id ASC LIMIT :limit"
    params["limit"] = limit

    rows = db.execute(text(query), params).mappings().all()
    data = [dict(r) for r in rows]

    return {
        "total_rows": len(data),
        "columns": [
            "emp_id",
            "name",
            "age",
            "date_of_birth",
            "qualification",
            "experience",
            "mobile_no",
            "city",
            "state",
            "current_salary",
            "active_project",
        ],
        "data": data,
    }


@router.get("/table-data/{table_name}", summary="Browse all rows from a specific database table")
def get_table_data(
    table_name: str,
    db: Session = Depends(get_db),
    limit: int = Query(200, ge=1, le=500),
) -> Dict[str, Any]:
    """Returns rows from a specific table safely."""
    # Whitelist check
    allowed = ["employees", "address", "salary", "projects", "project_employee"]
    clean_name = table_name.lower().strip()
    if clean_name not in allowed:
        return {"error": f"Table '{table_name}' is not accessible or does not exist.", "data": []}

    result = db.execute(text(f'SELECT * FROM "{clean_name}" ORDER BY 1 ASC LIMIT :limit'), {"limit": limit})
    rows = [dict(r) for r in result.mappings().all()]
    cols = list(rows[0].keys()) if rows else []

    return {
        "table": clean_name,
        "total_rows": len(rows),
        "columns": cols,
        "data": rows,
    }
