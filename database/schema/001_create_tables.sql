-- =============================================================================
-- AI SQL Assistant - PostgreSQL Database Schema
-- File: database/schema/001_create_tables.sql
-- Description: DDL script creating all 5 core tables, constraints, foreign keys,
--              and indexes for the AI SQL Assistant project.
-- =============================================================================

-- Drop existing tables in reverse dependency order
DROP TABLE IF EXISTS project_employee CASCADE;
DROP TABLE IF EXISTS projects CASCADE;
DROP TABLE IF EXISTS salary CASCADE;
DROP TABLE IF EXISTS address CASCADE;
DROP TABLE IF EXISTS employees CASCADE;

-- -----------------------------------------------------------------------------
-- TABLE: employees
-- -----------------------------------------------------------------------------
CREATE TABLE employees (
    emp_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INTEGER,
    date_of_birth DATE NOT NULL,
    qualification VARCHAR(150),
    experience DECIMAL(4, 1) DEFAULT 0.0,
    mobile_no VARCHAR(20)
);


-- -----------------------------------------------------------------------------
-- TABLE: address
-- -----------------------------------------------------------------------------
CREATE TABLE address (
    address_id SERIAL PRIMARY KEY,
    emp_id INTEGER NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    CONSTRAINT fk_address_employees
        FOREIGN KEY (emp_id)
        REFERENCES employees(emp_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- -----------------------------------------------------------------------------
-- TABLE: salary
-- -----------------------------------------------------------------------------
CREATE TABLE salary (
    salary_id SERIAL PRIMARY KEY,
    emp_id INTEGER NOT NULL,
    salary_amount DECIMAL(12, 2) NOT NULL,
    from_date DATE NOT NULL,
    to_date DATE NULL,
    CONSTRAINT fk_salary_employees
        FOREIGN KEY (emp_id)
        REFERENCES employees(emp_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT chk_salary_amount_positive
        CHECK (salary_amount > 0),
    CONSTRAINT chk_salary_dates
        CHECK (to_date IS NULL OR to_date >= from_date)
);

-- -----------------------------------------------------------------------------
-- TABLE: projects
-- -----------------------------------------------------------------------------
CREATE TABLE projects (
    project_id SERIAL PRIMARY KEY,
    project_name VARCHAR(150) NOT NULL UNIQUE,
    from_date DATE NOT NULL,
    to_date DATE NULL,
    CONSTRAINT chk_project_dates
        CHECK (to_date IS NULL OR to_date >= from_date)
);

-- -----------------------------------------------------------------------------
-- TABLE: project_employee
-- -----------------------------------------------------------------------------
CREATE TABLE project_employee (
    project_employee_id SERIAL PRIMARY KEY,
    project_id INTEGER NOT NULL,
    emp_id INTEGER NOT NULL,
    from_date DATE NOT NULL,
    to_date DATE NULL,
    CONSTRAINT fk_project_employee_projects
        FOREIGN KEY (project_id)
        REFERENCES projects(project_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_project_employee_employees
        FOREIGN KEY (emp_id)
        REFERENCES employees(emp_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT chk_project_employee_dates
        CHECK (to_date IS NULL OR to_date >= from_date)
);

-- =============================================================================
-- INDEXES FOR PERFORMANCE OPTIMIZATION
-- =============================================================================

-- employees indexes
CREATE INDEX IF NOT EXISTS idx_employees_name ON employees(name);
CREATE INDEX IF NOT EXISTS idx_employees_age ON employees(age);


-- address indexes
CREATE INDEX IF NOT EXISTS idx_address_city ON address(city);
CREATE INDEX IF NOT EXISTS idx_address_emp_id ON address(emp_id);

-- salary indexes
CREATE INDEX IF NOT EXISTS idx_salary_emp_id ON salary(emp_id);
CREATE INDEX IF NOT EXISTS idx_salary_amount ON salary(salary_amount);
CREATE INDEX IF NOT EXISTS idx_salary_dates ON salary(from_date, to_date);

-- projects indexes
CREATE INDEX IF NOT EXISTS idx_projects_name ON projects(project_name);
CREATE INDEX IF NOT EXISTS idx_projects_from_date ON projects(from_date);

-- project_employee indexes
CREATE INDEX IF NOT EXISTS idx_project_employee_emp_id ON project_employee(emp_id);
CREATE INDEX IF NOT EXISTS idx_project_employee_project_id ON project_employee(project_id);
CREATE INDEX IF NOT EXISTS idx_project_employee_dates ON project_employee(from_date, to_date);
