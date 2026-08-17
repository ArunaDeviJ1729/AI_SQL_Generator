# AI SQL Assistant

AI SQL Assistant is a full-stack application that allows users to query a PostgreSQL database using natural language.

Instead of writing SQL manually, users can ask questions such as:

> Show employee names and their salaries where salary is above 25000

The application uses a **Groq-powered LLM** to generate SQL, validates the generated query for security, executes the read-only query against PostgreSQL, and displays the results through a React frontend.

---

## 🚀 Features

<<<<<<< HEAD
| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, Lucide React, Axios |
| **Backend** | Python 3.10+, FastAPI, Pydantic v2, SQLAlchemy 2.0, Uvicorn |
| **Database** | PostgreSQL 16 (`ai_sql_assistant`) |

| **AI / LLM** | OpenAI API (`gpt-4o-mini` / `gpt-4o`) via Official OpenAI Python SDK *(Step 4)* |
=======
* Natural-language database querying
* AI-powered SQL generation using Groq
* PostgreSQL database integration
* Employee, salary, project and project-assignment queries
* Multi-table SQL queries
* City-based filtering
* Salary filtering and sorting
* Dynamic result columns
* AI-generated explanations
* Read-only SQL execution
* SQL security validation
* Destructive query protection
* Multiple SQL statement protection
* Maximum **100 rows** per AI-generated SQL query
* Pagination for API list endpoints
* Application health monitoring
* PostgreSQL health monitoring
* Structured API error handling
* Responsive React frontend
* Automated backend testing
* Database query validation
* Production frontend build validation
>>>>>>> e78e5e4cab541ee1d5c3a0bae394fa8f38741709

---

## 🛠️ Technology Stack

| Layer           | Technology                                                  |
| --------------- | ----------------------------------------------------------- |
| Backend         | Python 3.10+, FastAPI, Pydantic v2, SQLAlchemy 2.0, Uvicorn |
| Database        | PostgreSQL 14+                                              |
| AI / LLM        | Groq API                                                    |
| Frontend        | React, TypeScript, Vite                                     |
| Styling         | Tailwind CSS                                                |
| API             | REST API                                                    |
| Testing         | Python unittest / FastAPI TestClient                        |
| Version Control | Git / GitHub                                                |

---

## 🏗️ Architecture

```text
User
  │
  ▼
React + TypeScript Frontend
  │
  │ REST API
  ▼
FastAPI Backend
  │
  ├── AI SQL Service
  │       │
  │       ▼
  │     Groq LLM
  │       │
  │       ▼
  │   Generated SQL
  │
  ├── SQL Security Validation
  │
  ▼
PostgreSQL
  │
  ▼
Query Results
  │
  ▼
Frontend
```

---

## 📁 Project Structure

```text
AI-SQL-Assistant/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── v1/
│   │   │   │   └── endpoints/
│   │   │   │       ├── ai.py
│   │   │   │       ├── assignments.py
│   │   │   │       ├── employees.py
│   │   │   │       ├── health.py
│   │   │   │       ├── projects.py
│   │   │   │       └── salaries.py
│   │   │   └── deps.py
│   │   │
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── utils/
│   │   └── main.py
│   │
│   ├── tests/
│   │   ├── test_api.py
│   │   └── run_tests.py
│   │
│   ├── requirements.txt
│   └── .env.example
│
├── database/
│   ├── schema/
│   ├── seed/
│   ├── init_db.py
│   └── test_queries.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── services/
│   │   └── types/
│   ├── package.json
│   └── vite.config.ts
│
├── docs/
│   ├── architecture.md
│   └── database_schema.md
│
├── .env.example
├── .gitignore
└── README.md
```

---

## 🗄️ Database

The application uses PostgreSQL.

### Database

```text
ai_sql_assistant
```

### Main Tables

```text
employees
address
salary
projects
project_employee
```

### Relationships

```text
employees
   │
   ├── address
   │
   ├── salary
   │
   └── project_employee
            │
            └── projects
```

---

## 🤖 AI / Groq Integration

The application uses the **Groq API** to convert natural-language questions into SQL.

The AI layer:

1. Understands the user's question.
2. Identifies the required tables and columns.
3. Generates a read-only SQL query.
4. Applies requested filters and conditions.
5. Returns the SQL to the backend.
6. The backend validates the SQL before execution.

The Groq configuration is stored in environment variables.

Example:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_configured_groq_model
```

The model can be changed through the environment configuration without modifying the application code.

---

## 🔐 SQL Security

The AI SQL endpoint is **read-only**.

Only `SELECT` and safe read-only `WITH` queries are allowed.

The application blocks destructive SQL operations including:

```text
INSERT
UPDATE
DELETE
DROP
ALTER
TRUNCATE
CREATE
GRANT
REVOKE
```

Multiple SQL statements are also blocked.

For example:

```sql
SELECT * FROM employees;
DROP TABLE employees;
```

will be rejected.

This prevents AI-generated SQL from modifying or deleting database data.

---

## 📊 Query Result Limit

AI-generated SQL queries are limited to a maximum of:

```text
100 rows
```

This limit helps protect application performance and prevents unexpectedly large result sets.

Example generated query:

```sql
SELECT e.name, s.salary_amount
FROM employees e
JOIN salary s ON e.emp_id = s.emp_id
WHERE s.salary_amount > 25000
LIMIT 100;
```

API list endpoints use pagination with parameters such as:

```text
page
page_size
```

---

## 💬 Example Queries

### Employees

```text
Show all employees
```

```text
Show employees in Chennai
```

```text
Find employee named Priya
```

### Salaries

```text
Who has salary above 25000?
```

```text
Show employee names and their salaries where salary is above 25000
```

```text
Show employees with salary between 50000 and 80000
```

### Employee Details

```text
Show employees with their name, experience and date of birth
```

### City + Salary

```text
Show all employees in Chennai with their salaries
```

Example result:

```text
Name           City       Salary
---------------------------------
Aarav Sharma   Chennai    75000
```

### Projects

```text
Show all active projects
```

```text
Show employees assigned to projects
```

```text
Show project assignments for employee 1
```

---

## 🔌 API Endpoints

### Health

```http
GET /api/health
GET /api/health/db
```

### Employees

```http
GET /api/employees
GET /api/employees/{emp_id}
```

Supported filters include:

```text
search
city
page
page_size
sort_by
sort_order
```

### Projects

```http
GET /api/projects
GET /api/projects/{project_id}
```

### Salaries

```http
GET /api/salaries
```

Supported filters include:

```text
min_salary
max_salary
emp_id
sort_by
sort_order
```

### Project Assignments

```http
GET /api/project-assignments
```

Supported filters include:

```text
project_id
emp_id
is_active
```

### AI Test

```http
POST /api/v1/ai/test
```

### AI SQL

```http
POST /api/v1/ai/sql
```

Example:

```json
{
  "prompt": "Show employees in Chennai with their salaries"
}
```

---

## ⚙️ Backend Setup

### 1. Clone the repository

```bash
git clone https://github.com/thulasiraj716/AI-SQL-Generator.git
cd AI-SQL-Generator
```

### 2. Create a virtual environment

```bash
cd backend
python -m venv venv
```

### 3. Activate the environment

Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Copy the example environment file and configure the database and Groq credentials.

```env
DATABASE_URL=postgresql://username:password@localhost:5432/ai_sql_assistant
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_configured_groq_model
```

### 6. Start the backend

```bash
uvicorn app.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

---

## 📖 API Documentation

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

ReDoc:

```text
http://127.0.0.1:8000/redoc
```

---

## 🗃️ Database Setup

Create the PostgreSQL database:

```text
ai_sql_assistant
```

Run the database schema:

```text
database/schema/001_create_tables.sql
```

Load the seed data:

```text
database/seed/001_seed_data.sql
```

Database initialization can also be performed using:

```bash
python database/init_db.py
```

---

## 💻 Frontend Setup

Open a new terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend:

```text
http://localhost:5173
```

---

## 🧪 Testing

### Backend API Tests

From the backend directory:

```powershell
python .\tests\run_tests.py
```

The automated test suite covers:

* Health endpoints
* Database health
* Employee APIs
* Employee search
* City filtering
* Employee sorting
* Employee details
* Project APIs
* Project filtering
* Project details
* Salary filtering
* Salary sorting
* Project assignments
* Pagination validation
* Invalid salary validation
* Invalid sort fields
* AI validation
* AI SQL generation
* AI SQL execution
* SQL security
* Multiple SQL statement protection
* Read-only CTE queries

### Test Result

```text
Ran 38 tests

OK

[SUCCESS] All 38 tests passed successfully!
```

### Database Query Validation

```bash
python database/test_queries.py
```

### Frontend Production Build

```bash
cd frontend
npm run build
```

The production build was successfully validated without compilation errors.

---

## 🩺 Health Monitoring

Application health:

```http
GET /api/health
```

Database health:

```http
GET /api/health/db
```

The frontend displays the application and PostgreSQL connection status.

---

## 🚨 Error Handling

The backend provides structured errors for common failure scenarios.

Examples:

```text
EMPLOYEE_NOT_FOUND
PROJECT_NOT_FOUND
INVALID_SALARY_RANGE
INVALID_SORT_FIELD
NON_SELECT_QUERY
MULTIPLE_SQL_STATEMENTS
VALIDATION_ERROR
```

Common HTTP responses:

| Status | Meaning               |
| ------ | --------------------- |
| 200    | Success               |
| 400    | Bad Request           |
| 404    | Resource Not Found    |
| 422    | Validation Error      |
| 500    | Internal Server Error |

---

## 🔒 Environment & Security

Never commit sensitive credentials.

Do not upload:

```text
.env
API keys
Database passwords
Secret tokens
Private credentials
```

Use:

```text
.env.example
```

to document required environment variables.

The repository's `.gitignore` excludes the actual `.env` file.

---

## 📦 Production Build

Frontend production build:

```bash
cd frontend
npm run build
```

Backend production server example:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## 🔄 Application Flow

```text
Natural Language Question
          │
          ▼
      React UI
          │
          ▼
    FastAPI Backend
          │
          ▼
      Groq LLM
          │
          ▼
    Generated SQL
          │
          ▼
    SQL Validator
       │       │
     Safe    Unsafe
       │       │
       ▼       ▼
 PostgreSQL   Reject
       │
       ▼
 Query Results
       │
       ▼
    React UI
```

---

## ✅ Project Status

| Component            | Status      |
| -------------------- | ----------- |
| Backend              | ✅ Completed |
| PostgreSQL           | ✅ Completed |
| Groq AI Integration  | ✅ Completed |
| Natural Language SQL | ✅ Completed |
| SQL Security         | ✅ Completed |
| Employee APIs        | ✅ Completed |
| Salary APIs          | ✅ Completed |
| Project APIs         | ✅ Completed |
| Assignment APIs      | ✅ Completed |
| Frontend             | ✅ Completed |
| Health Monitoring    | ✅ Completed |
| Automated Testing    | ✅ Completed |
| Database Validation  | ✅ Completed |
| Production Build     | ✅ Completed |
| GitHub Repository    | ✅ Completed |

---

## 📌 Repository

GitHub:

https://github.com/thulasiraj716/AI-SQL-Generator

---

## 👨‍💻 Project Summary

AI SQL Assistant provides a secure and user-friendly way to interact with structured PostgreSQL data using natural language.

The system combines:

**React + TypeScript + FastAPI + PostgreSQL + Groq AI**

with SQL validation and a 100-row result limit to provide controlled, read-only database querying.

