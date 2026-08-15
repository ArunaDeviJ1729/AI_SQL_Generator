# 🚀 AI SQL Assistant

A production-style full-stack application that transforms natural language questions into safe, optimized PostgreSQL queries using OpenAI LLMs, executes them in real time, and visualizes the results through a modern React interface.

---

## 🏗️ Architecture & Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, Lucide React, Axios |
| **Backend** | Python 3.10+, FastAPI, Pydantic v2, SQLAlchemy 2.0, Uvicorn |
| **Database** | PostgreSQL 14+ (`ai_sql_assistant`) |
| **AI / LLM** | OpenAI API (`gpt-4o-mini` / `gpt-4o`) via Official OpenAI Python SDK *(Step 4)* |

---

## 📁 Monorepo Project Structure

```
ai-sql-assistant/
├── backend/                  # FastAPI Python application
│   ├── app/
│   │   ├── api/              # API routers and endpoints
│   │   │   ├── v1/
│   │   │   │   └── endpoints/
│   │   │   │       ├── health.py        # Health & DB diagnostic endpoints
│   │   │   │       ├── employees.py     # Employee listing & detail APIs
│   │   │   │       ├── projects.py      # Project listing & team member APIs
│   │   │   │       ├── salaries.py      # Salary query & filtering APIs
│   │   │   │       └── assignments.py   # Project allocation APIs
│   │   │   │   └── __init__.py
│   │   │   ├── __init__.py
│   │   │   └── deps.py
│   │   ├── core/             # Application settings & logging
│   │   │   ├── config.py     # Pydantic Settings with DATABASE_* envs
│   │   │   └── logging.py    # Structured logging
│   │   ├── db/               # Database session & Base models
│   │   │   ├── base.py       # Metadata registry
│   │   │   └── session.py    # SQLAlchemy engine & sessionmaker
│   │   ├── models/           # SQLAlchemy ORM models
│   │   │   ├── employee.py
│   │   │   ├── address.py
│   │   │   ├── salary.py
│   │   │   ├── project.py
│   │   │   └── project_employee.py
│   │   ├── schemas/          # Pydantic validation schemas
│   │   │   ├── common.py     # Pagination & Error response schemas
│   │   │   ├── employee.py
│   │   │   ├── address.py
│   │   │   ├── salary.py
│   │   │   ├── project.py
│   │   │   ├── project_assignment.py
│   │   │   └── health.py
│   │   ├── services/         # Layered business logic & query services
│   │   │   ├── employee_service.py
│   │   │   ├── project_service.py
│   │   │   ├── salary_service.py
│   │   │   └── assignment_service.py
│   │   ├── utils/            # Utilities & exception definitions
│   │   │   └── exceptions.py # Standard domain exceptions
│   │   └── main.py           # FastAPI entrypoint
│   ├── tests/                # Automated API test suite
│   │   ├── test_api.py       # Integration tests with TestClient & in-memory DB
│   │   └── run_tests.py      # Test runner script
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/                 # Vite + React + TypeScript web application
│   ├── public/
│   ├── src/
│   │   ├── components/       # Reusable UI components
│   │   ├── layouts/          # Page layouts
│   │   ├── pages/            # View pages
│   │   ├── services/         # Axios API clients
│   │   ├── types/            # TypeScript interfaces
│   │   ├── hooks/            # Custom React hooks
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.ts
│
├── database/                 # Database scripts & DDL
│   ├── schema/
│   │   └── 001_create_tables.sql # PostgreSQL table DDL, constraints & indexes
│   ├── seed/
│   │   └── 001_seed_data.sql     # Seed data: 25 employees, 6 projects, revisions
│   ├── init_db.py            # Automated PostgreSQL DB creation & seeder
│   └── test_queries.py       # Validation suite running 15 benchmark queries
│
├── docs/                     # Documentation & diagrams
│   ├── architecture.md
│   └── database_schema.md
│
├── .env.example              # Central environment template
├── .gitignore                # Comprehensive gitignore
└── README.md                 # Project documentation
```

---

## 🗄️ Database Tables & Schema

1. **`employees`**: `emp_id` (PK), `name` (Indexed), `date_of_birth`, `qualification`, `experience`, `mobile_no`
2. **`address`**: `address_id` (PK), `emp_id` (FK), `city` (Indexed), `state`, `country`
3. **`salary`**: `salary_id` (PK), `emp_id` (FK), `salary_amount` (Indexed), `from_date` (Indexed), `to_date`
4. **`projects`**: `project_id` (PK), `project_name` (UNIQUE, Indexed), `from_date` (Indexed), `to_date`
5. **`project_employee`**: `project_employee_id` (PK), `project_id` (FK), `emp_id` (FK), `from_date`, `to_date`

---

## 🚀 STEP 3 — Professional FastAPI REST API Layer

### 1. Running the Backend

#### Step A: Activate Virtual Environment & Install Dependencies
```bash
cd backend

# Create virtual environment (if not already created)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

#### Step B: Environment Configuration
Copy `.env.example` to `.env` in the root directory:
```env
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=ai_sql_assistant
DATABASE_USER=postgres
DATABASE_PASSWORD=your_actual_postgres_password

APP_ENV=development
LOG_LEVEL=INFO
CORS_ORIGINS=["http://localhost:5173", "http://127.0.0.1:5173"]
```

#### Step C: Start FastAPI Development Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

### 2. Interactive Documentation & Health Checks

- **Swagger UI Interactive Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc Interactive Docs**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Application Health Check**: [http://localhost:8000/api/health](http://localhost:8000/api/health)
  ```json
  {
    "status": "ok",
    "service": "AI SQL Assistant API",
    "version": "1.0.0"
  }
  ```
- **PostgreSQL Database Health Check**: [http://localhost:8000/api/health/db](http://localhost:8000/api/health/db)
  ```json
  {
    "status": "ok",
    "database": "ai_sql_assistant",
    "host": "localhost",
    "port": 5432,
    "tables_found": 5,
    "tables": ["address", "employees", "project_employee", "projects", "salary"],
    "message": "Successfully connected to database 'ai_sql_assistant' at localhost:5432.",
    "error": null
  }
  ```

---

### 3. Complete REST API Reference

#### 👤 Employees
| Method | Endpoint | Query Parameters | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/employees` | `page`, `page_size`, `search`, `city`, `sort_by`, `sort_order` | Paginated employee list with city & active salary |
| `GET` | `/api/employees/{emp_id}` | Path: `emp_id` (int) | Comprehensive employee details with address, salary history & project assignments |

#### 📂 Projects
| Method | Endpoint | Query Parameters | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/projects` | `page`, `page_size`, `search`, `is_active`, `sort_by`, `sort_order` | Paginated project list with member count and active status |
| `GET` | `/api/projects/{project_id}` | Path: `project_id` (int) | Project detail with assigned team member allocations |

#### 💰 Salaries
| Method | Endpoint | Query Parameters | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/salaries` | `page`, `page_size`, `min_salary`, `max_salary`, `emp_id`, `is_current`, `sort_by`, `sort_order` | Paginated salary records with range filtering |

#### 🤝 Project Assignments
| Method | Endpoint | Query Parameters | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/project-assignments` | `page`, `page_size`, `emp_id`, `project_id`, `is_active`, `sort_by`, `sort_order` | Paginated employee-project allocations with relational names |

#### 🤖 AI & Natural Language SQL
| Method | Endpoint | Payload | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/ai/test` | `{"prompt": string}` | Test AI LLM connectivity & prompt responses |
| `POST` | `/api/v1/ai/sql` | `{"prompt": string}` | Convert natural language to safe SQL, execute against PostgreSQL, and return results & explanation |

---

### 4. Standardized Error Contract

All error responses across the API adhere to the standardized schema:
```json
{
  "error": {
    "code": "EMPLOYEE_NOT_FOUND",
    "message": "Employee with ID '999' was not found.",
    "details": null
  }
}
```

---

### 5. Running the Automated Test Suite

Run the automated backend test suite (38 tests covering health, listing, search, filters, relations, 404s, validation errors, AI SQL execution/safety rules, and multi-attribute relational projections):

```bash
python backend/tests/run_tests.py
```

Output:
```
======================================================================
AI SQL Assistant - Running Backend API Test Suite
======================================================================
Ran 38 tests in 0.43s
[SUCCESS] All 38 tests passed successfully!
```

---

## 💻 Running the Frontend Web Application

#### Step A: Install Dependencies
```bash
cd frontend
npm install
```

#### Step B: Start Vite Development Server
```bash
npm run dev
```

The application will be accessible at: [http://localhost:5173](http://localhost:5173)

---

## 🛡️ SQL Security & Safety Guardrails

The application enforces multi-layered safety guardrails for AI-generated SQL:
1. **SELECT / CTE Only**: Queries must start with `SELECT` or `WITH ... SELECT`.
2. **Forbidden Keyword Filter**: Strictly blocks `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE`, `CREATE`, `GRANT`, `REVOKE`, `MERGE`.
3. **Single Statement Enforcement**: Disallows semicolons within queries to prevent SQL injection chaining.
4. **Enforced Limit**: Automatically applies `LIMIT 100` if not explicitly specified.
5. **Backend Secret Protection**: `OPENAI_API_KEY` / `GROQ_API_KEY` is loaded exclusively into backend server memory and is never exposed to the frontend.

---

## 💬 Example Natural-Language Queries

| Category | Example Question | Generated SQL Target |
| :--- | :--- | :--- |
| **City + Salary Filter** | `Show all employees in Chennai with their salaries` | `SELECT e.name, a.city, s.salary_amount FROM employees e JOIN address a ON ... JOIN salary s ON ... WHERE a.city = 'Chennai'` |
| **Salary Threshold** | `Who has salary above 25000?` | `SELECT e.name, s.salary_amount FROM employees e JOIN salary s ON ... WHERE s.salary_amount > 25000` |
| **Multi-Join Query** | `Who has salary above 24000 and is located in Chennai and works on Dynamics 365?` | 4-table join across `employees`, `address`, `salary`, `project_employee`, and `projects` |
| **Aggregations** | `Which cities have employees with the highest and lowest salaries?` | Group by `address.city` with `MIN` / `MAX(salary_amount)` |
| **Project Kickoff** | `List employees and their project details where the project started in February 2025` | Filter `projects.from_date BETWEEN '2025-02-01' AND '2025-02-28'` |
| **Workforce Distribution** | `Show the number of employees in each city` | `SELECT city, COUNT(*) FROM address GROUP BY city` |
