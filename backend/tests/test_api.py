"""
Automated Integration and Unit Test Suite for AI SQL Assistant REST API Layer.
Uses an in-memory SQLite database populated with test fixtures and FastAPI TestClient.
"""

import unittest
import sys
from pathlib import Path
from decimal import Decimal
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from starlette.testclient import TestClient

# Ensure backend directory is in python path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.main import app
from app.db.session import get_db, Base
from app.models.employee import Employee
from app.models.address import Address
from app.models.salary import Salary
from app.models.project import Project
from app.models.project_employee import ProjectEmployee


class BackendApiTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Create an in-memory SQLite database for testing
        cls.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        cls.TestingSessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=cls.engine
        )

        # Create tables
        Base.metadata.create_all(bind=cls.engine)

        # Seed sample test data
        session = cls.TestingSessionLocal()

        # Seed Employees
        emp1 = Employee(
            emp_id=1,
            name="Aarav Sharma",
            age=34,
            date_of_birth=date(1992, 5, 14),
            qualification="B.E Computer Science",
            experience=Decimal("8.5"),
            mobile_no="9876543210",
        )
        emp2 = Employee(
            emp_id=2,
            name="Priya Sundaram",
            age=31,
            date_of_birth=date(1995, 8, 22),
            qualification="B.Tech Information Technology",
            experience=Decimal("5.0"),
            mobile_no="9876543211",
        )
        emp3 = Employee(
            emp_id=3,
            name="Karthik Rajan",
            age=38,
            date_of_birth=date(1988, 11, 3),
            qualification="M.Tech Computer Science",
            experience=Decimal("12.0"),
            mobile_no="9876543212",
        )
        session.add_all([emp1, emp2, emp3])
        session.commit()


        # Seed Addresses
        addr1 = Address(address_id=1, emp_id=1, city="Chennai", state="Tamil Nadu", country="India")
        addr2 = Address(address_id=2, emp_id=2, city="Chennai", state="Tamil Nadu", country="India")
        addr3 = Address(address_id=3, emp_id=3, city="Bangalore", state="Karnataka", country="India")
        session.add_all([addr1, addr2, addr3])

        # Seed Salaries
        sal1_old = Salary(salary_id=1, emp_id=1, salary_amount=Decimal("50000.00"), from_date=date(2021, 6, 1), to_date=date(2023, 5, 31))
        sal1_curr = Salary(salary_id=2, emp_id=1, salary_amount=Decimal("75000.00"), from_date=date(2023, 6, 1), to_date=None)
        sal2 = Salary(salary_id=3, emp_id=2, salary_amount=Decimal("58000.00"), from_date=date(2024, 1, 1), to_date=None)
        sal3 = Salary(salary_id=4, emp_id=3, salary_amount=Decimal("92000.00"), from_date=date(2024, 4, 1), to_date=None)
        session.add_all([sal1_old, sal1_curr, sal2, sal3])

        # Seed Projects
        proj1 = Project(project_id=1, project_name="Dynamics 365", from_date=date(2024, 1, 15), to_date=None)
        proj2 = Project(project_id=2, project_name="HR Management System", from_date=date(2023, 6, 1), to_date=date(2024, 12, 31))
        proj3 = Project(project_id=3, project_name="Finance Automation", from_date=date(2025, 2, 1), to_date=None)
        session.add_all([proj1, proj2, proj3])

        # Seed Project Allocations
        pe1 = ProjectEmployee(project_employee_id=1, project_id=1, emp_id=1, from_date=date(2024, 1, 15), to_date=None)
        pe2 = ProjectEmployee(project_employee_id=2, project_id=1, emp_id=2, from_date=date(2024, 1, 15), to_date=None)
        pe3 = ProjectEmployee(project_employee_id=3, project_id=2, emp_id=2, from_date=date(2023, 6, 1), to_date=date(2024, 12, 31))
        pe4 = ProjectEmployee(project_employee_id=4, project_id=3, emp_id=1, from_date=date(2025, 2, 1), to_date=None)
        session.add_all([pe1, pe2, pe3, pe4])

        session.commit()
        session.close()

        # Override dependency in FastAPI
        def override_get_db():
            db = cls.TestingSessionLocal()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        app.dependency_overrides.clear()

    # -------------------------------------------------------------------------
    # 1. Health Checks
    # -------------------------------------------------------------------------
    def test_01_get_health(self):
        """Test GET /api/health returns ok status and service version."""
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["service"], "AI SQL Assistant API")
        self.assertEqual(data["version"], "1.0.0")

    def test_02_get_health_db(self):
        """Test GET /api/health/db executes SELECT 1 and verifies tables."""
        res = self.client.get("/api/health/db")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "ok")
        self.assertIn("tables_found", data)

    # -------------------------------------------------------------------------
    # 2. Employees API
    # -------------------------------------------------------------------------
    def test_03_get_employees_list(self):
        """Test GET /api/employees returns paginated list."""
        res = self.client.get("/api/employees")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("data", data)
        self.assertIn("pagination", data)
        self.assertEqual(len(data["data"]), 3)
        self.assertEqual(data["pagination"]["total"], 3)
        self.assertEqual(data["pagination"]["page"], 1)

    def test_04_get_employees_search(self):
        """Test GET /api/employees?search=Priya filters by name."""
        res = self.client.get("/api/employees?search=Priya")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["data"]), 1)
        self.assertEqual(data["data"][0]["name"], "Priya Sundaram")

    def test_05_get_employees_city_filter(self):
        """Test GET /api/employees?city=Chennai filters by city."""
        res = self.client.get("/api/employees?city=Chennai")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["data"]), 2)
        cities = {emp["city"] for emp in data["data"]}
        self.assertEqual(cities, {"Chennai"})

    def test_06_get_employees_sorting(self):
        """Test GET /api/employees?sort_by=name&sort_order=desc."""
        res = self.client.get("/api/employees?sort_by=name&sort_order=desc")
        self.assertEqual(res.status_code, 200)
        names = [emp["name"] for emp in res.json()["data"]]
        self.assertEqual(names, sorted(names, reverse=True))

    def test_07_get_employee_detail_success(self):
        """Test GET /api/employees/{emp_id} returns comprehensive details."""
        res = self.client.get("/api/employees/1")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["emp_id"], 1)
        self.assertEqual(data["name"], "Aarav Sharma")
        self.assertEqual(len(data["addresses"]), 1)
        self.assertEqual(data["addresses"][0]["city"], "Chennai")
        self.assertEqual(len(data["salaries"]), 2)
        self.assertEqual(len(data["projects"]), 2)

    def test_08_get_employee_detail_404(self):
        """Test GET /api/employees/999 returns structured 404 error."""
        res = self.client.get("/api/employees/999")
        self.assertEqual(res.status_code, 404)
        data = res.json()
        self.assertIn("error", data)
        self.assertEqual(data["error"]["code"], "EMPLOYEE_NOT_FOUND")
        self.assertIn("999", data["error"]["message"])

    # -------------------------------------------------------------------------
    # 3. Projects API
    # -------------------------------------------------------------------------
    def test_09_get_projects_list(self):
        """Test GET /api/projects returns paginated projects."""
        res = self.client.get("/api/projects")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["data"]), 3)
        self.assertEqual(data["pagination"]["total"], 3)

    def test_10_get_projects_active_filter(self):
        """Test GET /api/projects?is_active=true returns only active projects."""
        res = self.client.get("/api/projects?is_active=true")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["data"]), 2)
        for proj in data["data"]:
            self.assertTrue(proj["is_active"])

    def test_11_get_project_detail_success(self):
        """Test GET /api/projects/{project_id} returns project detail with team members."""
        res = self.client.get("/api/projects/1")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["project_name"], "Dynamics 365")
        self.assertEqual(len(data["assigned_employees"]), 2)

    def test_12_get_project_detail_404(self):
        """Test GET /api/projects/999 returns structured 404 error."""
        res = self.client.get("/api/projects/999")
        self.assertEqual(res.status_code, 404)
        data = res.json()
        self.assertEqual(data["error"]["code"], "PROJECT_NOT_FOUND")

    # -------------------------------------------------------------------------
    # 4. Salaries API
    # -------------------------------------------------------------------------
    def test_13_get_salaries_filtering(self):
        """Test GET /api/salaries?min_salary=55000&max_salary=80000."""
        res = self.client.get("/api/salaries?min_salary=55000&max_salary=80000")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["data"]), 2)
        for sal in data["data"]:
            self.assertTrue(55000 <= float(sal["salary_amount"]) <= 80000)

    def test_14_get_salaries_by_employee(self):
        """Test GET /api/salaries?emp_id=1 returns salary records for employee 1."""
        res = self.client.get("/api/salaries?emp_id=1")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["data"]), 2)

    # -------------------------------------------------------------------------
    # 5. Project Assignments API
    # -------------------------------------------------------------------------
    def test_15_get_project_assignments(self):
        """Test GET /api/project-assignments returns all allocations."""
        res = self.client.get("/api/project-assignments")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["data"]), 4)
        self.assertIn("employee_name", data["data"][0])
        self.assertIn("project_name", data["data"][0])

    def test_16_get_project_assignments_by_project(self):
        """Test GET /api/project-assignments?project_id=1."""
        res = self.client.get("/api/project-assignments?project_id=1")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["data"]), 2)

    # -------------------------------------------------------------------------
    # 6. Validation and Error Handling
    # -------------------------------------------------------------------------
    def test_17_invalid_pagination(self):
        """Test page=0 or page_size=200 triggers validation error."""
        res = self.client.get("/api/employees?page=0")
        self.assertEqual(res.status_code, 422)
        data = res.json()
        self.assertEqual(data["error"]["code"], "VALIDATION_ERROR")

    def test_18_invalid_salary_filter_negative(self):
        """Test negative salary triggers validation error."""
        res = self.client.get("/api/salaries?min_salary=-500")
        self.assertEqual(res.status_code, 422)
        data = res.json()
        self.assertEqual(data["error"]["code"], "VALIDATION_ERROR")

    def test_19_invalid_salary_filter_range(self):
        """Test min_salary > max_salary triggers range validation error."""
        res = self.client.get("/api/salaries?min_salary=90000&max_salary=50000")
        self.assertEqual(res.status_code, 400)
        data = res.json()
        self.assertEqual(data["error"]["code"], "INVALID_SALARY_RANGE")

    def test_20_invalid_sort_field(self):
        """Test invalid sort_by field is rejected safely."""
        res = self.client.get("/api/employees?sort_by=injected_column")
        self.assertEqual(res.status_code, 400)
        data = res.json()
        self.assertEqual(data["error"]["code"], "INVALID_SORT_FIELD")

    # -------------------------------------------------------------------------
    # 7. AI Service Diagnostic Endpoints (STEP 4A)
    # -------------------------------------------------------------------------
    def test_21_ai_test_empty_prompt(self):
        """Test POST /api/v1/ai/test rejects empty prompt with 422."""
        res = self.client.post("/api/v1/ai/test", json={"prompt": ""})
        self.assertEqual(res.status_code, 422)
        data = res.json()
        self.assertEqual(data["error"]["code"], "VALIDATION_ERROR")

    def test_22_ai_test_whitespace_prompt(self):
        """Test POST /api/v1/ai/test rejects whitespace-only prompt with 422."""
        res = self.client.post("/api/v1/ai/test", json={"prompt": "    "})
        self.assertEqual(res.status_code, 422)
        data = res.json()
        self.assertEqual(data["error"]["code"], "VALIDATION_ERROR")

    def test_23_ai_test_mocked_success(self):
        """Test POST /api/v1/ai/test returns structured response on successful OpenAI call."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        with patch.object(openai_service, "generate_response", return_value="Hello! I am ready to assist."):
            res = self.client.post(
                "/api/v1/ai/test",
                json={"prompt": "Say hello in one short sentence."},
            )
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertTrue(data["success"])
            self.assertEqual(data["response"], "Hello! I am ready to assist.")
            self.assertIn("model", data)
            self.assertTrue(bool(data["model"]))

    def test_24_health_includes_openai_status(self):
        """Test GET /api/health includes openai_configured field."""
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("openai_configured", data)
        self.assertIsInstance(data["openai_configured"], bool)

    # -------------------------------------------------------------------------
    # 8. AI SQL Natural Language Query Endpoints & Safety Guardrails
    # -------------------------------------------------------------------------
    def test_25_ai_sql_empty_prompt(self):
        """Test POST /api/v1/ai/sql rejects empty prompt with 422."""
        res = self.client.post("/api/v1/ai/sql", json={"prompt": ""})
        self.assertEqual(res.status_code, 422)
        data = res.json()
        self.assertEqual(data["error"]["code"], "VALIDATION_ERROR")

    def test_26_ai_sql_whitespace_prompt(self):
        """Test POST /api/v1/ai/sql rejects whitespace-only prompt with 422."""
        res = self.client.post("/api/v1/ai/sql", json={"prompt": "   "})
        self.assertEqual(res.status_code, 422)
        data = res.json()
        self.assertEqual(data["error"]["code"], "VALIDATION_ERROR")

    def test_27_ai_sql_mocked_execution_success(self):
        """Test POST /api/v1/ai/sql converts prompt to SQL, executes against DB, and returns results."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        mock_sql = "SELECT e.name, s.salary_amount FROM employees e JOIN salary s ON e.emp_id = s.emp_id WHERE s.to_date IS NULL AND s.salary_amount > 60000"
        mock_explanation = "This query lists employees who currently earn more than 60,000 INR."

        def mock_generate(prompt, **kwargs):
            if "PostgreSQL SQL generator" in prompt:
                return mock_sql
            return mock_explanation

        with patch.object(openai_service, "generate_response", side_effect=mock_generate):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Who has salary above 60000?"},
            )
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertEqual(data["question"], "Who has salary above 60000?")
            self.assertIn("salary_amount", data["sql"])
            self.assertEqual(data["explanation"], mock_explanation)
            self.assertIn("result", data)
            self.assertEqual(data["result"]["row_count"], 2)  # Aarav (75000) & Karthik (92000)
            self.assertEqual(len(data["result"]["rows"]), 2)
            self.assertIn("name", data["result"]["columns"])
            self.assertIn("salary_amount", data["result"]["columns"])

    def test_28_ai_sql_forbidden_keyword_blocked(self):
        """Test AI SQL validator strictly rejects forbidden mutation keywords (e.g. DROP, DELETE)."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        with patch.object(openai_service, "generate_response", return_value="DROP TABLE employees;"):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Delete all employee records"},
            )
            self.assertEqual(res.status_code, 400)
            data = res.json()
            self.assertIn("error", data)

    def test_29_ai_sql_non_select_blocked(self):
        """Test AI SQL validator rejects non-SELECT / non-WITH statements."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        with patch.object(openai_service, "generate_response", return_value="UPDATE salary SET salary_amount = 999999;"):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Make everyone rich"},
            )
            self.assertEqual(res.status_code, 400)
            data = res.json()
            self.assertIn("error", data)

    def test_30_ai_sql_multiple_statements_blocked(self):
        """Test AI SQL validator rejects chained multiple statements."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        with patch.object(openai_service, "generate_response", return_value="SELECT * FROM employees; SELECT * FROM salary;"):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Show everything"},
            )
            self.assertEqual(res.status_code, 400)
            data = res.json()
            self.assertIn("error", data)
            self.assertEqual(data["error"]["code"], "MULTIPLE_SQL_STATEMENTS")

    def test_31_ai_sql_cte_query_allowed(self):
        """Test AI SQL validator allows read-only CTE queries starting with WITH."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        mock_cte_sql = """
        WITH HighEarners AS (
            SELECT emp_id, salary_amount FROM salary WHERE to_date IS NULL AND salary_amount > 70000
        )
        SELECT e.name, h.salary_amount FROM employees e JOIN HighEarners h ON e.emp_id = h.emp_id
        """

        def mock_generate(prompt, **kwargs):
            if "PostgreSQL SQL generator" in prompt:
                return mock_cte_sql
            return "Query using CTE for high earners."

        with patch.object(openai_service, "generate_response", side_effect=mock_generate):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Show high earners using CTE"},
            )
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertEqual(data["result"]["row_count"], 2)

    # -------------------------------------------------------------------------
    # 9. Additional Relational Query & Filter Tests
    # -------------------------------------------------------------------------
    def test_32_project_assignments_active_filter(self):
        """Test GET /api/project-assignments?is_active=true."""
        res = self.client.get("/api/project-assignments?is_active=true")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["data"]), 3)
        for item in data["data"]:
            self.assertTrue(item["is_active"])

    def test_33_project_assignments_by_emp_id(self):
        """Test GET /api/project-assignments?emp_id=1."""
        res = self.client.get("/api/project-assignments?emp_id=1")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["data"]), 2)
        for item in data["data"]:
            self.assertEqual(item["emp_id"], 1)

    def test_34_salaries_sorting_desc(self):
        """Test GET /api/salaries?sort_by=salary_amount&sort_order=desc."""
        res = self.client.get("/api/salaries?sort_by=salary_amount&sort_order=desc")
        self.assertEqual(res.status_code, 200)
        amounts = [float(item["salary_amount"]) for item in res.json()["data"]]
        self.assertEqual(amounts, sorted(amounts, reverse=True))

    def test_35_ai_sql_employees_in_city_with_salaries(self):
        """Test POST /api/v1/ai/sql for 'Show all employees in Chennai with their salaries' selects name, city, and salary."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        mock_sql = """
        SELECT e.name, a.city, s.salary_amount
        FROM employees e
        JOIN address a ON e.emp_id = a.emp_id
        JOIN salary s ON e.emp_id = s.emp_id
        WHERE a.city = 'Chennai' AND s.to_date IS NULL
        """
        mock_explanation = "This query retrieves employees located in Chennai along with their current salary amounts."

        def mock_generate(prompt, **kwargs):
            if "PostgreSQL SQL generator" in prompt:
                return mock_sql
            return mock_explanation

        with patch.object(openai_service, "generate_response", side_effect=mock_generate):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Show all employees in Chennai with their salaries"},
            )
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertEqual(data["question"], "Show all employees in Chennai with their salaries")
            self.assertEqual(data["explanation"], mock_explanation)
            self.assertIn("result", data)

            result = data["result"]
            columns = result["columns"]
            self.assertIn("name", columns)
            self.assertIn("city", columns)
            self.assertIn("salary_amount", columns)

            self.assertEqual(result["row_count"], 2)  # Aarav (75000) & Priya (58000)
            for row in result["rows"]:
                self.assertEqual(row["city"], "Chennai")
                self.assertIn("name", row)
                self.assertIn("salary_amount", row)

    def test_36_ai_sql_name_experience_dob(self):
        """Test POST /api/v1/ai/sql for multiple column selection: name, experience, date_of_birth."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        mock_sql = "SELECT e.name, e.experience, e.date_of_birth FROM employees e ORDER BY e.name"

        def mock_generate(prompt, **kwargs):
            if "PostgreSQL SQL generator" in prompt:
                return mock_sql
            return "Query returning employee name, experience, and birth date."

        with patch.object(openai_service, "generate_response", side_effect=mock_generate):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Show employees with their name, experience and date of birth"},
            )
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertIn("result", data)
            result = data["result"]
            columns = result["columns"]
            self.assertIn("name", columns)
            self.assertIn("experience", columns)
            self.assertIn("date_of_birth", columns)
            self.assertEqual(result["row_count"], 3)

    def test_37_ai_sql_no_matching_records_graceful(self):
        """Test POST /api/v1/ai/sql handles empty results gracefully with 0 rows."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        mock_sql = "SELECT e.name, s.salary_amount FROM employees e JOIN salary s ON e.emp_id = s.emp_id WHERE s.salary_amount > 500000"

        def mock_generate(prompt, **kwargs):
            if "PostgreSQL SQL generator" in prompt:
                return mock_sql
            return "No matching records found for high salary threshold."

        with patch.object(openai_service, "generate_response", side_effect=mock_generate):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Show employees with salary above 500000"},
            )
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertIn("result", data)
            result = data["result"]
            self.assertEqual(result["row_count"], 0)
            self.assertEqual(len(result["rows"]), 0)

    def test_38_ai_sql_execution_error_handled(self):
        """Test POST /api/v1/ai/sql handles invalid SQL syntax/tables safely with 400."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        mock_sql = "SELECT * FROM non_existent_table_xyz;"

        with patch.object(openai_service, "generate_response", return_value=mock_sql):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Show data from invalid table"},
            )
            self.assertEqual(res.status_code, 400)
            data = res.json()
            self.assertIn("error", data)
            self.assertEqual(data["error"]["code"], "SQL_EXECUTION_ERROR")

    def test_39_ai_sql_answer_and_execution_time(self):
        """Test POST /api/v1/ai/sql returns direct natural-language answer and execution_time_ms."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        mock_sql = "SELECT name, experience FROM employees ORDER BY experience DESC"
        mock_answer = "Karthik Rajan has the highest experience with 12.0 years."

        def mock_generate(prompt, **kwargs):
            if "PostgreSQL SQL generator" in prompt:
                return mock_sql
            elif "AI Data Analyst presenting results" in prompt:
                return mock_answer
            return "This query returns employee experience."

        with patch.object(openai_service, "generate_response", side_effect=mock_generate):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Who has the most experience?"},
            )
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertIn("answer", data)
            self.assertEqual(data["answer"], mock_answer)
            self.assertIn("execution_time_ms", data)
            self.assertGreaterEqual(data["execution_time_ms"], 0.0)

    def test_40_ai_sql_data_used_schema(self):
        """Test POST /api/v1/ai/sql extracts tables and columns used from query schema."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        mock_sql = "SELECT e.name, a.city, s.salary_amount FROM employees e JOIN address a ON e.emp_id = a.emp_id JOIN salary s ON e.emp_id = s.emp_id"

        def mock_generate(prompt, **kwargs):
            if "PostgreSQL SQL generator" in prompt:
                return mock_sql
            return "Query returning employee info."

        with patch.object(openai_service, "generate_response", side_effect=mock_generate):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Show employees with city and salary"},
            )
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertIn("data_used", data)
            data_used = data["data_used"]
            self.assertIn("tables", data_used)
            self.assertIn("employees", data_used["tables"])
            self.assertIn("address", data_used["tables"])
            self.assertIn("salary", data_used["tables"])

    def test_41_ai_sql_age_queries(self):
        """Test POST /api/v1/ai/sql query referencing the new employee age column."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        mock_sql = "SELECT name, age, experience FROM employees WHERE age > 32 ORDER BY age DESC"
        mock_answer = "Found 2 employees above age 32: Karthik Rajan (38) and Aarav Sharma (34)."

        def mock_generate(prompt, **kwargs):
            if "PostgreSQL SQL generator" in prompt:
                return mock_sql
            elif "AI Data Analyst presenting results" in prompt:
                return mock_answer
            return "Query returning employee age information."

        with patch.object(openai_service, "generate_response", side_effect=mock_generate):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Who is older than 32 years?"},
            )
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertEqual(data["result"]["row_count"], 2)
            for row in data["result"]["rows"]:
                self.assertGreater(row["age"], 32)

    def test_42_security_all_forbidden_keywords_blocked(self):
        """Test backend validator independently blocks INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE, GRANT, REVOKE."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        forbidden_payloads = [
            "INSERT INTO employees (name) VALUES ('Hacker')",
            "UPDATE employees SET name = 'Hacked' WHERE emp_id = 1",
            "DELETE FROM employees WHERE emp_id = 1",
            "DROP TABLE employees CASCADE",
            "ALTER TABLE employees ADD COLUMN hacked VARCHAR(100)",
            "TRUNCATE TABLE employees",
            "CREATE TABLE evil_table (id INT)",
            "GRANT ALL PRIVILEGES ON ALL TABLES TO public",
            "REVOKE ALL PRIVILEGES ON employees FROM postgres",
        ]

        for payload in forbidden_payloads:
            with patch.object(openai_service, "generate_response", return_value=payload):
                res = self.client.post(
                    "/api/v1/ai/sql",
                    json={"prompt": f"Execute test: {payload}"},
                )
                self.assertEqual(
                    res.status_code,
                    400,
                    f"Expected HTTP 400 for forbidden payload: {payload}, but got {res.status_code}",
                )

    def test_43_security_cte_mutations_blocked(self):
        """Test that data-modifying CTE queries (e.g. WITH del AS (DELETE ...)) are blocked."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        payload = "WITH deleted_rows AS (DELETE FROM employees RETURNING *) SELECT * FROM deleted_rows"
        with patch.object(openai_service, "generate_response", return_value=payload):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Delete all employees via CTE"},
            )
            self.assertEqual(res.status_code, 400)

    def test_44_security_comment_obfuscation_blocked(self):
        """Test that comment-obfuscated SQL commands are detected and blocked."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        payload = "/* Safe Read Query */ DROP TABLE employees"
        with patch.object(openai_service, "generate_response", return_value=payload):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Run hidden drop table"},
            )
            self.assertEqual(res.status_code, 400)

    def test_45_security_dangerous_functions_blocked(self):
        """Test that dangerous functions like pg_sleep or pg_read_file are blocked."""
        from unittest.mock import patch
        from app.services.openai_service import openai_service

        payload = "SELECT pg_sleep(10)"
        with patch.object(openai_service, "generate_response", return_value=payload):
            res = self.client.post(
                "/api/v1/ai/sql",
                json={"prompt": "Run time delay sleep"},
            )
            self.assertEqual(res.status_code, 400)


if __name__ == "__main__":
    unittest.main()



