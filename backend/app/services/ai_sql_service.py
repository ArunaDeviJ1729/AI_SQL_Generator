"""
AI SQL Service Layer.

Converts natural-language questions into safe SQL using Groq,
validates the generated SQL, executes read-only queries against
PostgreSQL, and returns the results with an explanation.
"""

import re
from typing import Any, Dict, List

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.services.openai_service import openai_service
from app.utils.exceptions import AIServiceError, ValidationError


class AISQLService:
    """Service for natural-language to SQL conversion and execution."""

    ALLOWED_TABLES = {
        "employee",
        "employees",
        "address",
        "addresses",
        "salary",
        "salaries",
        "project",
        "projects",
        "project_employee",
        "project_employees",
    }

    FORBIDDEN_KEYWORDS = {
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "TRUNCATE",
        "CREATE",
        "GRANT",
        "REVOKE",
        "MERGE",
    }

    def generate_sql(self, question: str) -> str:
        """Generate SQL from a natural-language question."""

        schema = """
Database: PostgreSQL

Tables:

employees (
    emp_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    qualification VARCHAR(150),
    experience DECIMAL(4, 1),
    mobile_no VARCHAR(20)
)

address (
    address_id SERIAL PRIMARY KEY,
    emp_id INTEGER REFERENCES employees(emp_id),
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL
)

salary (
    salary_id SERIAL PRIMARY KEY,
    emp_id INTEGER REFERENCES employees(emp_id),
    salary_amount DECIMAL(12, 2) NOT NULL,
    from_date DATE NOT NULL,
    to_date DATE
)

projects (
    project_id SERIAL PRIMARY KEY,
    project_name VARCHAR(150) NOT NULL UNIQUE,
    from_date DATE NOT NULL,
    to_date DATE
)

project_employee (
    project_employee_id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES projects(project_id),
    emp_id INTEGER REFERENCES employees(emp_id),
    from_date DATE NOT NULL,
    to_date DATE
)

Table Relationships:
- employees.emp_id = address.emp_id
- employees.emp_id = salary.emp_id
- employees.emp_id = project_employee.emp_id
- projects.project_id = project_employee.project_id

Important:
- Current salary: salary.to_date IS NULL
- Current project assignment: project_employee.to_date IS NULL
- City: address.city
- Salary amount: salary.salary_amount
- Project start date: projects.from_date
"""

        prompt = f"""
You are a PostgreSQL SQL generator.

Convert the user's natural-language question into ONE safe,
read-only PostgreSQL query.

{schema}

Rules:

1. Return ONLY SQL.
2. Do not return markdown.
3. The query must be read-only.
4. The query must begin with SELECT or WITH.
5. WITH queries are allowed when using CTEs.
6. Never use INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE,
   CREATE, GRANT, REVOKE, or MERGE.
7. Only use the tables and columns defined in the schema.
8. Never modify database data.
9. Use PostgreSQL syntax.
10. Always add LIMIT {settings.MAX_QUERY_LIMIT}, unless a LIMIT
    already exists.
11. Do not use multiple SQL statements.
12. Column Selection: Always select all attributes mentioned or filtered in the user question:
    - When city is asked or filtered (e.g. 'in Chennai', 'in Bangalore', 'by city'), include `a.city` in the SELECT clause.
    - When salary is asked or filtered, include `s.salary_amount` in the SELECT clause.
    - When project is asked or filtered, include `p.project_name` in the SELECT clause.
    - For employee queries, include `e.name` in the SELECT clause.
    - Example: For 'employees in Chennai with their salaries', SELECT `e.name, a.city, s.salary_amount`.
13. For highest/lowest salary questions, use salary.salary_amount
    and join employees/address when city or employee information
    is requested.
14. For city questions, join address `a` using employees.emp_id =
    a.emp_id and include `a.city` in SELECT.
15. For project questions, join project_employee `pe` on employees.emp_id =
    pe.emp_id and join projects `p` on pe.project_id = p.project_id.
16. For current salary questions, prefer salary.to_date IS NULL.
17. If the question cannot be answered using the available tables,
    return:

SELECT 'Unable to answer from available data' AS message

User question:
{question}
"""

        try:
            sql = openai_service.generate_response(
                prompt=prompt,
                temperature=0.0,
            )
        except Exception as exc:
            raise AIServiceError(
                message=f"Failed to generate SQL: {str(exc)}",
                code="AI_SQL_GENERATION_ERROR",
                status_code=502,
            )

        sql = self._clean_sql(sql)

        self.validate_sql(sql)

        return sql

    def generate_explanation(self, question: str, sql: str) -> str:
        """Generate a short human-readable explanation for the query."""

        prompt = f"""
You are explaining a database query to a normal business user.

User question:
{question}

Generated PostgreSQL query:
{sql}

Write a short and simple explanation of what this query does.

Rules:
1. Use plain English.
2. Maximum 2 sentences.
3. Do not show SQL.
4. Do not mention internal AI/model details.
5. Explain what information is being searched and what the result
   represents.
6. Do not invent information that is not present in the question
   or SQL.

Return ONLY the explanation.
"""

        try:
            explanation = openai_service.generate_response(
                prompt=prompt,
                temperature=0.2,
            )

            explanation = self._clean_explanation(explanation)

            if not explanation:
                return "This query searches the database for information matching your question."

            return explanation

        except Exception:
            # Explanation failure should not make an otherwise
            # successful SQL query fail.
            return (
                "This query searches the database and returns the "
                "records that match your question."
            )

    def _clean_explanation(self, explanation: str) -> str:
        """Clean the AI-generated explanation."""

        if not explanation:
            return ""

        explanation = explanation.strip()

        explanation = re.sub(
            r"^```(?:text|markdown)?\s*",
            "",
            explanation,
            flags=re.IGNORECASE,
        )

        explanation = re.sub(
            r"\s*```$",
            "",
            explanation,
        )

        explanation = explanation.strip()

        # Remove accidental prefixes.
        explanation = re.sub(
            r"^(Explanation\s*:\s*)",
            "",
            explanation,
            flags=re.IGNORECASE,
        )

        return explanation.strip()

    def _clean_sql(self, sql: str) -> str:
        """Remove markdown formatting and surrounding whitespace."""

        if not sql:
            return ""

        sql = sql.strip()

        sql = re.sub(
            r"^```sql\s*",
            "",
            sql,
            flags=re.IGNORECASE,
        )

        sql = re.sub(
            r"^```\s*",
            "",
            sql,
        )

        sql = re.sub(
            r"\s*```$",
            "",
            sql,
        )

        return sql.strip()

    def validate_sql(self, sql: str) -> None:
        """Validate generated SQL as read-only SQL."""

        if not sql:
            raise ValidationError(
                "Generated SQL is empty.",
                code="EMPTY_SQL",
            )

        normalized = sql.strip().upper()

        # Allow both:
        #
        # SELECT ...
        #
        # and:
        #
        # WITH ... AS (...)
        # SELECT ...
        #
        # CTE queries are still read-only when they ultimately
        # contain a SELECT.
        if not (
            normalized.startswith("SELECT")
            or normalized.startswith("WITH")
        ):
            raise ValidationError(
                "Only SELECT queries are allowed.",
                code="NON_SELECT_QUERY",
            )

        # Block dangerous SQL keywords.
        for keyword in self.FORBIDDEN_KEYWORDS:
            if re.search(
                rf"\b{keyword}\b",
                normalized,
            ):
                raise ValidationError(
                    f"SQL contains forbidden keyword: {keyword}",
                    code="FORBIDDEN_SQL",
                )

        # Prevent multiple SQL statements.
        if ";" in normalized[:-1]:
            raise ValidationError(
                "Multiple SQL statements are not allowed.",
                code="MULTIPLE_SQL_STATEMENTS",
            )

    def execute_sql(
        self,
        db: Session,
        sql: str,
    ) -> Dict[str, Any]:
        """Execute validated read-only SQL and return structured results."""

        self.validate_sql(sql)

        # Add LIMIT when the AI did not generate one.
        normalized = sql.strip().upper()

        if not re.search(
            r"\bLIMIT\s+\d+\b",
            normalized,
        ):
            sql = (
                f"{sql.rstrip(';')} "
                f"LIMIT {settings.MAX_QUERY_LIMIT}"
            )

        try:
            result = db.execute(text(sql))

            rows = result.mappings().all()

            data: List[Dict[str, Any]] = [
                dict(row) for row in rows
            ]

            return {
                "columns": list(result.keys()),
                "rows": data,
                "row_count": len(data),
            }

        except Exception as exc:
            raise AIServiceError(
                message=f"SQL execution failed: {str(exc)}",
                code="SQL_EXECUTION_ERROR",
                status_code=400,
            )

    def ask(
        self,
        db: Session,
        question: str,
    ) -> Dict[str, Any]:
        """
        Convert question to SQL, execute it, generate an explanation,
        and return the complete response.
        """

        if not question or not question.strip():
            raise ValidationError(
                "Question cannot be empty.",
                code="EMPTY_QUESTION",
            )

        question = question.strip()

        # Step 1: Generate SQL.
        sql = self.generate_sql(question)

        # Step 2: Execute SQL.
        result = self.execute_sql(
            db,
            sql,
        )

        # Step 3: Generate a user-friendly explanation.
        explanation = self.generate_explanation(
            question,
            sql,
        )

        # Step 4: Return everything to the frontend.
        return {
            "question": question,
            "explanation": explanation,
            "sql": sql,
            "result": result,
            "model": settings.GROQ_MODEL,
        }


ai_sql_service = AISQLService()