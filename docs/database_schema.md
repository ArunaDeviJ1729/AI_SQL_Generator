# Database Schema Documentation

## Overview

The AI SQL Assistant utilizes a normalized PostgreSQL relational database model representing an enterprise organization's workforce, geographical distributions, compensation packages, and project allocations.

---

## Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    employees ||--o{ address : "resides at"
    employees ||--o{ salary : "receives"
    employees ||--o{ project_employee : "allocated to"
    projects ||--o{ project_employee : "staffed by"

    employees {
        int emp_id PK "Auto-generated SERIAL PRIMARY KEY"
        varchar name "Employee full name (Indexed)"
        date date_of_birth "Date of birth"
        varchar qualification "Academic qualification"
        numeric experience "Years of experience (DECIMAL 4,1)"
        varchar mobile_no "Contact mobile number"
    }

    address {
        int address_id PK "Auto-generated SERIAL PRIMARY KEY"
        int emp_id FK "References employees(emp_id) ON DELETE CASCADE"
        varchar city "City of residence (Indexed)"
        varchar state "State/Province"
        varchar country "Country (Default: India)"
    }

    salary {
        int salary_id PK "Auto-generated SERIAL PRIMARY KEY"
        int emp_id FK "References employees(emp_id) ON DELETE CASCADE"
        numeric salary_amount "Compensation amount (Indexed)"
        date from_date "Effective start date (Indexed)"
        date to_date "Effective end date (NULL if current)"
    }

    projects {
        int project_id PK "Auto-generated SERIAL PRIMARY KEY"
        varchar project_name "Project name (UNIQUE, Indexed)"
        date from_date "Project kickoff date"
        date to_date "Project completion date (NULL if active)"
    }

    project_employee {
        int project_employee_id PK "Auto-generated SERIAL PRIMARY KEY"
        int project_id FK "References projects(project_id) ON DELETE CASCADE"
        int emp_id FK "References employees(emp_id) ON DELETE CASCADE"
        date from_date "Allocation start date"
        date to_date "Allocation roll-off date (NULL if active)"
    }
```

---

## Table Definitions

### 1. `employees`
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `emp_id` | `SERIAL` | `PRIMARY KEY` | Unique identifier for each employee |
| `name` | `VARCHAR(100)` | `NOT NULL, INDEXED` | Full employee name |
| `date_of_birth` | `DATE` | `NOT NULL` | Date of birth |
| `qualification`| `VARCHAR(150)`| `NULLABLE` | Highest degree / certification |
| `experience` | `DECIMAL(4, 1)`| `DEFAULT 0.0` | Professional experience in years |
| `mobile_no` | `VARCHAR(20)` | `NULLABLE` | Contact mobile number |

### 2. `address`
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `address_id` | `SERIAL` | `PRIMARY KEY` | Unique address ID |
| `emp_id` | `INTEGER` | `NOT NULL, FK -> employees(emp_id) ON DELETE CASCADE, INDEXED` | Associated employee |
| `city` | `VARCHAR(100)` | `NOT NULL, INDEXED` | City name (e.g., Chennai, Mumbai, Bangalore) |
| `state` | `VARCHAR(100)` | `NOT NULL` | State name |
| `country` | `VARCHAR(100)` | `NOT NULL, DEFAULT 'India'` | Country name |

### 3. `salary`
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `salary_id` | `SERIAL` | `PRIMARY KEY` | Unique salary record ID |
| `emp_id` | `INTEGER` | `NOT NULL, FK -> employees(emp_id) ON DELETE CASCADE, INDEXED` | Associated employee |
| `salary_amount`| `DECIMAL(12, 2)`| `NOT NULL, CHECK (salary_amount > 0), INDEXED` | Monetary salary compensation |
| `from_date` | `DATE` | `NOT NULL, INDEXED` | Effective start date |
| `to_date` | `DATE` | `NULLABLE, CHECK (to_date IS NULL OR to_date >= from_date)` | Effective end date (NULL for active) |

### 4. `projects`
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `project_id` | `SERIAL` | `PRIMARY KEY` | Unique project ID |
| `project_name`| `VARCHAR(150)`| `NOT NULL, UNIQUE, INDEXED` | Project name (e.g., Dynamics 365) |
| `from_date` | `DATE` | `NOT NULL, INDEXED` | Project kickoff date |
| `to_date` | `DATE` | `NULLABLE, CHECK (to_date IS NULL OR to_date >= from_date)` | Target completion date (NULL for active) |

### 5. `project_employee`
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `project_employee_id` | `SERIAL` | `PRIMARY KEY` | Unique assignment record ID |
| `project_id` | `INTEGER` | `NOT NULL, FK -> projects(project_id) ON DELETE CASCADE, INDEXED` | Project reference |
| `emp_id` | `INTEGER` | `NOT NULL, FK -> employees(emp_id) ON DELETE CASCADE, INDEXED` | Employee reference |
| `from_date` | `DATE` | `NOT NULL` | Allocation start date |
| `to_date` | `DATE` | `NULLABLE, CHECK (to_date IS NULL OR to_date >= from_date)` | Roll-off date |

---

## Seed Data Summary

- **25 Fictional Employees**: Diverse qualifications (B.E CS, B.Tech IT, MBA, M.Tech, BCA, MCA, B.Sc CS) and experience (0.5 to 14.5 years).
- **6 Indian Tech Metros**: Chennai, Coimbatore, Madurai, Bangalore, Hyderabad, Mumbai.
- **6 Core Projects**:
  1. *Dynamics 365* (Active)
  2. *HR Management System* (Completed: 2023-06-01 to 2024-12-31)
  3. *Warehouse Management* (Active: started 2024-03-01)
  4. *Customer Portal* (Active: started 2024-08-01)
  5. *Finance Automation* (Active: started February 2025)
  6. *Safety Management System* (Planned: started February 2025)
- **Salary Distributions**:
  - Range: ₹21,000 to ₹98,000
  - Multiple historical revisions for 8 employees to support time-series queries.
