"""
AI SQL Service Layer.

Converts natural-language questions into safe SQL using dynamic schema introspection
and Groq / OpenAI LLM, validates generated SQL for strict read-only safety,
executes queries against PostgreSQL, measures execution time, extracts data used (schema tables/columns),
and generates direct natural-language answers and explanations.
"""

import re
import time
from typing import Any, Dict, List, Optional, Set

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import logger
from app.services.openai_service import openai_service
from app.utils.exceptions import AIServiceError, ValidationError


class AISQLService:
    """Service for dynamic schema reading, natural-language to safe SQL conversion, and analytics execution."""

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

    # Strict forbidden mutation & administrative keywords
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
        "UPSERT",
        "REPLACE",
        "EXEC",
        "EXECUTE",
        "CALL",
        "DO",
        "PREPARE",
        "DEALLOCATE",
        "COPY",
        "LOAD",
        "VACUUM",
        "REINDEX",
        "REFRESH",
        "LOCK",
        "COMMENT",
        "SET",
        "RESET",
        "SHUTDOWN",
        "DISCARD",
        "LISTEN",
        "NOTIFY",
        "INTO OUTFILE",
        "INTO DUMPFILE",
    }

    # Forbidden dangerous PostgreSQL functions & catalog tables
    FORBIDDEN_PATTERNS = [
        r"\bpg_sleep\b",
        r"\bpg_read_file\b",
        r"\bpg_write_file\b",
        r"\bpg_read_binary_file\b",
        r"\bpg_ls_dir\b",
        r"\bdblink\b",
        r"\bpg_shadow\b",
        r"\bpg_authid\b",
    ]


    CANONICAL_SCHEMA = """
Database: PostgreSQL

Tables:

employees (
    emp_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INTEGER,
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

Table Relationships & Foreign Keys:
- employees.emp_id = address.emp_id
- employees.emp_id = salary.emp_id
- employees.emp_id = project_employee.emp_id
- projects.project_id = project_employee.project_id

Business Logic Rules:
- Current active salary: salary.to_date IS NULL
- Current active project assignment: project_employee.to_date IS NULL
- City location: address.city
- Salary amount: salary.salary_amount
- Project start date: projects.from_date
"""

    def get_database_schema(self, db: Optional[Session] = None) -> str:
        """
        Dynamically introspect database schema from active PostgreSQL / SQLite session.
        Falls back gracefully to canonical schema if inspection is unavailable.
        """
        if db is None:
            return self.CANONICAL_SCHEMA

        try:
            bind = db.get_bind()
            inspector = inspect(bind)
            table_names = inspector.get_table_names()

            if not table_names:
                return self.CANONICAL_SCHEMA

            schema_lines = [
                f"Database Dialect: {bind.dialect.name.upper()}",
                "\nIntrospected Database Tables & Columns:",
            ]

            for table in table_names:
                # Filter out system tables if any
                if table.startswith("pg_") or table.startswith("sql_"):
                    continue

                columns = inspector.get_columns(table)
                col_defs = []
                for col in columns:
                    type_str = str(col.get("type", "VARCHAR"))
                    pk_str = " PRIMARY KEY" if col.get("primary_key") else ""
                    nullable = "" if col.get("nullable", True) else " NOT NULL"
                    col_defs.append(f"    {col['name']} {type_str}{pk_str}{nullable}")

                fks = inspector.get_foreign_keys(table)
                for fk in fks:
                    referred_table = fk.get("referred_table")
                    constrained_cols = ", ".join(fk.get("constrained_columns", []))
                    referred_cols = ", ".join(fk.get("referred_columns", []))
                    col_defs.append(f"    -- FK: {constrained_cols} -> {referred_table}({referred_cols})")

                cols_joined = ",\n".join(col_defs)
                schema_lines.append(f"\n{table} (\n{cols_joined}\n)")

            schema_lines.append("\nTable Relationships:")
            schema_lines.append("- employees.emp_id = address.emp_id")
            schema_lines.append("- employees.emp_id = salary.emp_id")
            schema_lines.append("- employees.emp_id = project_employee.emp_id")
            schema_lines.append("- projects.project_id = project_employee.project_id")
            schema_lines.append("\nImportant Semantics:")
            schema_lines.append("- Active / Current salary: salary.to_date IS NULL")
            schema_lines.append("- Active project assignment: project_employee.to_date IS NULL")
            schema_lines.append("- Employee city: address.city")
            schema_lines.append("- Salary amount: salary.salary_amount")

            return "\n".join(schema_lines)

        except Exception as exc:
            logger.warning(f"Dynamic schema introspection fallback: {exc}")
            return self.CANONICAL_SCHEMA

    def generate_sql(self, question: str, db: Optional[Session] = None) -> str:
        """Generate safe SQL from a natural-language question using dynamic schema context."""

        schema = self.get_database_schema(db)

        prompt = f"""
You are an expert PostgreSQL SQL generator.

Convert the user's natural-language question into ONE safe, optimized, read-only PostgreSQL query based on the database schema below.

{schema}

Safety and Formatting Rules:
1. Return ONLY the raw SQL query.
2. Do not include markdown codeblocks (no ```sql).
3. The query MUST be strictly read-only (SELECT or WITH ... SELECT).
4. CTE queries are allowed starting with WITH.
5. Strictly FORBIDDEN keywords: INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE, GRANT, REVOKE, MERGE, EXEC.
6. Only use tables and columns present in the schema.
7. Always add LIMIT {settings.MAX_QUERY_LIMIT}, unless an explicit LIMIT is already defined.
8. Do not output multiple SQL statements or semicolons within queries.
9. Column Selection Guidelines:
   - When city is asked or filtered (e.g. 'in Chennai', 'by city'), include `a.city` in the SELECT clause.
   - When salary is asked or filtered, include `s.salary_amount` in the SELECT clause.
   - When project is asked or filtered, include `p.project_name` in the SELECT clause.
   - For employee questions, include `e.name` in the SELECT clause.
   - Example: For 'employees in Chennai with their salaries', SELECT `e.name, a.city, s.salary_amount`.
10. For highest/lowest salary questions, use salary.salary_amount and join employees/address when city or employee info is asked.
11. For city questions, join address `a` using `employees.emp_id = a.emp_id` and include `a.city` in SELECT.
14. Aggregation and Grouping Rules:
    - Never `GROUP BY e.name` or `GROUP BY e.emp_id` when computing `COUNT(*)`, because each employee is unique and every row will just return `1`.
    - If the user asks for total employee count (e.g. 'total employees', 'how many employees'), generate `SELECT COUNT(*) AS total_employees FROM employees`.
    - If grouping is requested by a category (e.g. 'by city', 'by project', 'by qualification', 'by age group'), GROUP BY the category column (e.g. `a.city`, `p.project_name`, `e.qualification`).
    - If the user asks to list employees and also see the total count, use a window function: `SELECT e.name, COUNT(*) OVER() AS total_employees FROM employees e`.
15. If the question cannot be answered using the available tables, return:
SELECT 'Unable to answer from available data' AS message


User Question:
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
        """Generate a short human-readable explanation of how the query works."""

        prompt = f"""
You are explaining a database query to a business user.

User question:
{question}

Generated PostgreSQL query:
{sql}

Write a short and clear explanation of what this query does.

Rules:
1. Use plain English.
2. Maximum 2 sentences.
3. Do not show SQL syntax.
4. Explain what information is being searched and what the result represents.

Return ONLY the explanation text.
"""

        try:
            explanation = openai_service.generate_response(
                prompt=prompt,
                temperature=0.2,
            )
            explanation = self._clean_text(explanation)
            if not explanation:
                return "This query searches the database for records matching your question."
            return explanation
        except Exception:
            return "This query searches the database and returns the records matching your criteria."

    def generate_direct_answer(
        self,
        question: str,
        sql: str,
        rows: List[Dict[str, Any]],
        columns: List[str],
    ) -> str:
        """
        Generate a direct, factual natural-language answer to the user's question
        using the actual result data returned from the database.
        """
        if not rows:
            return "No matching records were found in the database for your query."

        # Prepare a concise summary of rows for LLM context (up to 12 rows)
        sample_rows = rows[:12]
        sample_str = str(sample_rows)

        prompt = f"""
You are an AI Data Analyst presenting results directly to a user.

User Question:
{question}

Generated SQL:
{sql}

Database Result Summary:
Total Rows Returned: {len(rows)}
Columns: {', '.join(columns)}
First Rows Sample:
{sample_str}

Task:
Directly answer the user's question in 1 to 3 clear, natural sentences using the actual data returned above.
- Mention specific names, numbers, cities, amounts, or counts from the data.
- If asked for highest/lowest/counts/salaries, state the specific numbers directly.
- Always format compensation and salary values with the Indian Rupee symbol (₹), e.g., ₹25,000, ₹75,000.
- Do NOT start with 'Based on the SQL query' or 'The query returned'. State the direct factual answer immediately.


Return ONLY the direct answer.
"""

        try:
            answer = openai_service.generate_response(
                prompt=prompt,
                temperature=0.2,
                max_tokens=300,
            )
            answer = self._clean_text(answer)
            if answer:
                return answer
        except Exception as exc:
            logger.warning(f"LLM direct answer generation fallback: {exc}")

        # Rule-based fallback if LLM is unreachable
        return self._synthesize_fallback_answer(question, rows, columns)

    def _synthesize_fallback_answer(
        self,
        question: str,
        rows: List[Dict[str, Any]],
        columns: List[str],
    ) -> str:
        """Synthesize a robust, accurate answer when LLM call is unavailable."""
        q_lower = question.lower()
        row_count = len(rows)

        # Extreme salary query
        if "highest" in q_lower or "lowest" in q_lower or "salary" in q_lower:
            salary_cols = [c for c in columns if "salary" in c.lower() or "amount" in c.lower()]
            name_cols = [c for c in columns if "name" in c.lower() or "emp" in c.lower()]
            city_cols = [c for c in columns if "city" in c.lower()]

            if salary_cols and rows:
                sal_col = salary_cols[0]
                valid = [r for r in rows if r.get(sal_col) is not None]
                if valid:
                    try:
                        sorted_rows = sorted(valid, key=lambda r: float(r[sal_col]), reverse=True)
                        top = sorted_rows[0]
                        bottom = sorted_rows[-1]
                        top_val = f"₹{float(top[sal_col]):,.0f}"
                        bot_val = f"₹{float(bottom[sal_col]):,.0f}"

                        top_who = top.get(name_cols[0]) if name_cols else (top.get(city_cols[0]) if city_cols else "")
                        bot_who = bottom.get(name_cols[0]) if name_cols else (bottom.get(city_cols[0]) if city_cols else "")

                        if "highest" in q_lower and "lowest" in q_lower:
                            return f"The highest value is {top_val} ({top_who}) and the lowest is {bot_val} ({bot_who}) across {row_count} records."
                        elif "highest" in q_lower:
                            return f"The highest record is {top_who} with {top_val}."
                        elif "lowest" in q_lower:
                            return f"The lowest record is {bot_who} with {bot_val}."
                    except Exception:
                        pass

        if "count" in q_lower or "number of" in q_lower:
            return f"Found {row_count} matching entries matching your criteria in the database."

        return f"Found {row_count} matching {'record' if row_count == 1 else 'records'} in the database for '{question}'."

    def extract_data_used(self, sql: str) -> Dict[str, Any]:
        """
        Extract referenced schema tables and columns from the generated SQL statement.
        """
        tables_found: Set[str] = set()
        columns_found: Set[str] = set()

        canonical_map = {
            "employee": "employees",
            "employees": "employees",
            "address": "address",
            "addresses": "address",
            "salary": "salary",
            "salaries": "salary",
            "project": "projects",
            "projects": "projects",
            "project_employee": "project_employee",
            "project_employees": "project_employee",
        }

        sql_lower = sql.lower()

        for alias, canonical in canonical_map.items():
            if re.search(rf"\b{alias}\b", sql_lower):
                tables_found.add(canonical)

        # Fallback table search
        table_matches = re.findall(r"(?:from|join)\s+([a-zA-Z0-9_]+)", sql, re.IGNORECASE)
        for t in table_matches:
            t_clean = t.lower()
            if t_clean in canonical_map:
                tables_found.add(canonical_map[t_clean])

        # Extract projected columns from SELECT ... FROM
        select_match = re.search(r"SELECT\s+(.*?)\s+FROM", sql, re.IGNORECASE | re.DOTALL)
        if select_match:
            raw_cols = select_match.group(1).split(",")
            for raw in raw_cols:
                clean_col = raw.strip()
                # Remove alias like 'AS something'
                clean_col = re.sub(r"\s+AS\s+.*", "", clean_col, flags=re.IGNORECASE).strip()
                if clean_col and clean_col != "*":
                    columns_found.add(clean_col)

        table_list = sorted(list(tables_found)) or ["employees"]
        column_list = sorted(list(columns_found))

        return {
            "tables": table_list,
            "columns": column_list,
            "tables_count": len(table_list),
            "summary": f"Accessed {len(table_list)} table{'s' if len(table_list) != 1 else ''}: {', '.join(table_list)}",
        }

    def _clean_text(self, text_val: str) -> str:
        """Clean markdown wrapping from text."""
        if not text_val:
            return ""
        cleaned = text_val.strip()
        cleaned = re.sub(r"^```(?:text|markdown)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        cleaned = re.sub(r"^(?:Explanation|Answer)\s*:\s*", "", cleaned, flags=re.IGNORECASE)
        return cleaned.strip()

    def _fix_postgres_syntax(self, query: str) -> str:
        """Auto-fix common PostgreSQL syntax quirks such as unparenthesized UNION branches."""
        if not query:
            return ""

        trimmed = query.strip()
        # If query has UNION / UNION ALL and branches have ORDER BY or LIMIT but no wrapping parentheses
        if "UNION" in trimmed.upper() and not trimmed.startswith("(") and not trimmed.upper().startswith("WITH"):
            parts = re.split(r"\s+(UNION(?:\s+ALL)?)\s+", trimmed, flags=re.IGNORECASE)
            if len(parts) >= 3:
                new_parts = []
                for part in parts:
                    if part.upper().startswith("UNION"):
                        new_parts.append(part)
                    else:
                        branch = part.strip()
                        if not (branch.startswith("(") and branch.endswith(")")):
                            new_parts.append(f"({branch})")
                        else:
                            new_parts.append(branch)
                return "\n".join(new_parts)

        return query

    def _clean_sql(self, sql: str) -> str:
        """Extract clean SQL from model response, handling markdown blocks and commentary."""
        if not sql:
            return ""

        cleaned = sql.strip()

        # 1. If markdown code block exists (```sql ... ``` or ``` ... ```), extract the content inside
        fence_match = re.search(r"```(?:sql)?\s*([\s\S]*?)\s*```", cleaned, re.IGNORECASE)
        if fence_match:
            cleaned = fence_match.group(1).strip()
        else:
            # Strip opening/closing code ticks if open-ended
            cleaned = re.sub(r"^```(?:sql)?\s*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\s*```$", "", cleaned)

        # 2. Extract query starting from SELECT, WITH, or parenthesized (SELECT/WITH
        query_match = re.search(
            r"((?:--[^\n]*\n\s*|/\*[\s\S]*?\*/\s*)*(?:\(|\bSELECT\b|\bWITH\b)[\s\S]*?)(?:;\s*(?:\n|\Z)|\Z)",
            cleaned,
            re.IGNORECASE,
        )
        if query_match:
            cleaned = query_match.group(1).strip()

        # Remove trailing semicolon if any
        cleaned = cleaned.rstrip(";").strip()

        # Apply PostgreSQL syntax fixes (e.g. UNION branch parentheses)
        cleaned = self._fix_postgres_syntax(cleaned)

        return cleaned

    def validate_sql(self, sql: str) -> None:
        """
        Validate that SQL is strictly safe, read-only, and free of injection vectors.
        Enforces:
        1. Non-empty string.
        2. Root query starts with SELECT or read-only WITH CTE.
        3. No forbidden DDL/DML/administrative keywords (INSERT, UPDATE, DELETE, DROP, etc.).
        4. No dangerous PostgreSQL functions or catalog table access.
        5. No stacked multi-statements or embedded semicolons.
        """
        if not sql or not sql.strip():
            raise ValidationError(
                "Generated SQL is empty.",
                code="EMPTY_SQL",
            )

        # Strip comments before checking syntax to prevent obfuscation
        code_without_comments = re.sub(r"--[^\n]*", "", sql)
        code_without_comments = re.sub(r"/\*[\s\S]*?\*/", "", code_without_comments).strip().upper()

        # Disallow semicolons inside statements to prevent chaining/stacked injection
        if ";" in code_without_comments:
            raise ValidationError(
                "Multiple SQL statements are not allowed.",
                code="MULTIPLE_SQL_STATEMENTS",
            )

        # Strip leading parentheses e.g. ((SELECT ...))
        stripped_start = code_without_comments.lstrip("() \t\n\r")

        if not (stripped_start.startswith("SELECT") or stripped_start.startswith("WITH")):
            raise ValidationError(
                "Only SELECT queries are allowed.",
                code="NON_SELECT_QUERY",
            )

        # Check for forbidden keywords with strict word-boundary matching
        for keyword in self.FORBIDDEN_KEYWORDS:
            if re.search(rf"\b{keyword}\b", code_without_comments):
                raise ValidationError(
                    f"SQL contains forbidden keyword or mutation command: {keyword}",
                    code="FORBIDDEN_SQL",
                )

        # Check for forbidden dangerous functions and catalog access
        for pattern in self.FORBIDDEN_PATTERNS:
            if re.search(pattern, code_without_comments, re.IGNORECASE):
                raise ValidationError(
                    "SQL contains forbidden or restricted database function/table.",
                    code="FORBIDDEN_FUNCTION_OR_CATALOG",
                )

    def execute_sql(
        self,
        db: Session,
        sql: str,
    ) -> Dict[str, Any]:
        """
        Execute validated read-only SQL, enforce database-level read-only session,
        measure execution time, and return structured results.
        """
        self.validate_sql(sql)

        # Enforce MAX_QUERY_LIMIT if absent or clamp if excessive
        normalized = sql.strip().upper()
        limit_match = re.search(r"\bLIMIT\s+(\d+)\b", normalized)
        if not limit_match:
            sql = f"{sql.rstrip(';')} LIMIT {settings.MAX_QUERY_LIMIT}"
        else:
            requested_limit = int(limit_match.group(1))
            if requested_limit > settings.MAX_QUERY_LIMIT:
                # Clamp down to max allowed limit
                sql = re.sub(r"\bLIMIT\s+\d+\b", f"LIMIT {settings.MAX_QUERY_LIMIT}", sql, flags=re.IGNORECASE)

        start_time = time.perf_counter()

        try:
            # Layer 2 Security: If PostgreSQL, enforce transaction read-only mode at kernel level
            dialect_name = ""
            try:
                bind = db.get_bind()
                dialect_name = bind.dialect.name.lower()
            except Exception:
                pass

            if "postgres" in dialect_name:
                db.execute(text("SET TRANSACTION READ ONLY;"))

            result = db.execute(text(sql))
            rows = result.mappings().all()
            execution_time_ms = round((time.perf_counter() - start_time) * 1000, 2)

            data: List[Dict[str, Any]] = [dict(row) for row in rows]
            columns = list(result.keys())

            return {
                "columns": columns,
                "rows": data,
                "row_count": len(data),
                "execution_time_ms": execution_time_ms,
            }

        except Exception as exc:
            db.rollback()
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
        Convert question to SQL using schema context, execute with safety validation,
        measure execution time, extract data used, and return direct answer + explanation.
        """
        if not question or not question.strip():
            raise ValidationError(
                "Question cannot be empty.",
                code="EMPTY_QUESTION",
            )

        question = question.strip()

        # Step 1: Generate SQL with dynamic schema reading
        sql = self.generate_sql(question, db=db)

        # Step 2: Execute SQL and measure execution time
        result = self.execute_sql(db, sql)

        # Step 3: Extract Data Used (tables & columns)
        data_used = self.extract_data_used(sql)

        # Step 4: Generate Direct Answer
        answer = self.generate_direct_answer(
            question=question,
            sql=sql,
            rows=result["rows"],
            columns=result["columns"],
        )

        # Step 5: Generate Query Explanation
        explanation = self.generate_explanation(question, sql)

        return {
            "question": question,
            "prompt": question,
            "answer": answer,
            "explanation": explanation,
            "sql": sql,
            "generated_sql": sql,
            "execution_time_ms": result.get("execution_time_ms", 0.0),
            "data_used": data_used,
            "result": result,
            "model": settings.GROQ_MODEL,
        }


ai_sql_service = AISQLService()