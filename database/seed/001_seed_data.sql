-- =============================================================================
-- AI SQL Assistant - PostgreSQL Seed Data
-- File: database/seed/001_seed_data.sql
-- Description: Comprehensive realistic fictional sample data for 25 employees,
--              addresses, salaries (including historical revisions), 6 projects,
--              and project allocations.
-- =============================================================================

-- Clear existing data and reset identity sequences
TRUNCATE TABLE project_employee, projects, salary, address, employees RESTART IDENTITY CASCADE;

-- -----------------------------------------------------------------------------
-- 1. SEED EMPLOYEES (25 Records)
-- -----------------------------------------------------------------------------
INSERT INTO employees (emp_id, name, date_of_birth, qualification, experience, mobile_no) VALUES
(1, 'Aarav Sharma', '1992-05-14', 'B.E Computer Science', 8.5, '9876543210'),
(2, 'Priya Sundaram', '1995-08-22', 'B.Tech Information Technology', 5.0, '9876543211'),
(3, 'Karthik Rajan', '1988-11-03', 'M.Tech Computer Science', 12.0, '9876543212'),
(4, 'Divya Narayanan', '1998-02-17', 'MCA', 3.5, '9876543213'),
(5, 'Sneha Krishnan', '2000-07-29', 'BCA', 1.5, '9876543214'),
(6, 'Rohan Deshmukh', '1990-03-12', 'B.E Computer Science', 10.0, '9876543215'),
(7, 'Ananya Kulkarni', '1996-09-05', 'MBA', 4.5, '9876543216'),
(8, 'Siddharth Joshi', '1986-12-19', 'M.Tech', 14.5, '9876543217'),
(9, 'Tanvi Patil', '1999-04-25', 'B.Tech Information Technology', 2.5, '9876543218'),
(10, 'Vikram Malhotra', '1991-06-30', 'B.E Computer Science', 9.0, '9876543219'),
(11, 'Neha Reddy', '1994-01-15', 'M.Tech', 6.5, '9876543220'),
(12, 'Arjun Hegde', '1997-10-08', 'B.Tech Information Technology', 4.0, '9876543221'),
(13, 'Kavya Nair', '2001-03-21', 'BCA', 1.0, '9876543222'),
(14, 'Rahul Varma', '1989-08-11', 'MBA', 11.0, '9876543223'),
(15, 'Swati Rao', '1993-12-04', 'MCA', 7.0, '9876543224'),
(16, 'Manoj Goud', '1996-05-18', 'B.Tech Information Technology', 5.0, '9876543225'),
(17, 'Harini Venkat', '2000-11-27', 'B.Sc Computer Science', 1.5, '9876543226'),
(18, 'Balaji Natarajan', '1987-04-09', 'M.Tech', 13.0, '9876543227'),
(19, 'Meera Chandran', '1995-07-14', 'B.E Computer Science', 5.5, '9876543228'),
(20, 'Dinesh Kumar', '1999-01-23', 'BCA', 2.0, '9876543229'),
(21, 'Preeti Soundar', '2001-08-16', 'B.Tech Information Technology', 0.5, '9876543230'),
(22, 'Murugan Pillai', '1992-10-31', 'MCA', 7.5, '9876543231'),
(23, 'Lakshmi Saravanan', '1996-06-12', 'B.E Computer Science', 4.0, '9876543232'),
(24, 'Vignesh Thevar', '1998-09-02', 'BCA', 3.0, '9876543233'),
(25, 'Deepa Pandian', '2000-02-14', 'B.Sc Computer Science', 1.0, '9876543234');

-- Synchronize employees sequence
SELECT setval(pg_get_serial_sequence('employees', 'emp_id'), COALESCE(MAX(emp_id), 1)) FROM employees;

-- -----------------------------------------------------------------------------
-- 2. SEED ADDRESS (25 Records covering Chennai, Coimbatore, Madurai, Bangalore, Hyderabad, Mumbai)
-- -----------------------------------------------------------------------------
INSERT INTO address (address_id, emp_id, city, state, country) VALUES
(1, 1, 'Chennai', 'Tamil Nadu', 'India'),
(2, 2, 'Chennai', 'Tamil Nadu', 'India'),
(3, 3, 'Chennai', 'Tamil Nadu', 'India'),
(4, 4, 'Chennai', 'Tamil Nadu', 'India'),
(5, 5, 'Chennai', 'Tamil Nadu', 'India'),
(6, 6, 'Mumbai', 'Maharashtra', 'India'),
(7, 7, 'Mumbai', 'Maharashtra', 'India'),
(8, 8, 'Mumbai', 'Maharashtra', 'India'),
(9, 9, 'Mumbai', 'Maharashtra', 'India'),
(10, 10, 'Bangalore', 'Karnataka', 'India'),
(11, 11, 'Bangalore', 'Karnataka', 'India'),
(12, 12, 'Bangalore', 'Karnataka', 'India'),
(13, 13, 'Bangalore', 'Karnataka', 'India'),
(14, 14, 'Hyderabad', 'Telangana', 'India'),
(15, 15, 'Hyderabad', 'Telangana', 'India'),
(16, 16, 'Hyderabad', 'Telangana', 'India'),
(17, 17, 'Hyderabad', 'Telangana', 'India'),
(18, 18, 'Coimbatore', 'Tamil Nadu', 'India'),
(19, 19, 'Coimbatore', 'Tamil Nadu', 'India'),
(20, 20, 'Coimbatore', 'Tamil Nadu', 'India'),
(21, 21, 'Coimbatore', 'Tamil Nadu', 'India'),
(22, 22, 'Madurai', 'Tamil Nadu', 'India'),
(23, 23, 'Madurai', 'Tamil Nadu', 'India'),
(24, 24, 'Madurai', 'Tamil Nadu', 'India'),
(25, 25, 'Madurai', 'Tamil Nadu', 'India');

-- Synchronize address sequence
SELECT setval(pg_get_serial_sequence('address', 'address_id'), COALESCE(MAX(address_id), 1)) FROM address;

-- -----------------------------------------------------------------------------
-- 3. SEED SALARY (Includes current and historical salaries for salary revisions)
-- -----------------------------------------------------------------------------
INSERT INTO salary (salary_id, emp_id, salary_amount, from_date, to_date) VALUES
-- Historical revisions for Emp 1 (Aarav Sharma)
(1, 1, 50000.00, '2021-06-01', '2023-05-31'),
(2, 1, 62000.00, '2023-06-01', '2024-05-31'),
(3, 1, 75000.00, '2024-06-01', NULL),

-- Historical revisions for Emp 2 (Priya Sundaram)
(4, 2, 40000.00, '2022-01-01', '2023-12-31'),
(5, 2, 58000.00, '2024-01-01', NULL),

-- Historical revisions for Emp 3 (Karthik Rajan)
(6, 3, 70000.00, '2020-01-01', '2022-06-30'),
(7, 3, 82000.00, '2022-07-01', '2024-03-31'),
(8, 3, 92000.00, '2024-04-01', NULL),

-- Current salary for Emp 4
(9, 4, 42000.00, '2023-01-01', NULL),

-- Current salary for Emp 5
(10, 5, 28000.00, '2024-01-01', NULL),

-- Historical revisions for Emp 6 (Rohan Deshmukh)
(11, 6, 65000.00, '2021-03-01', '2023-08-31'),
(12, 6, 88000.00, '2023-09-01', NULL),

-- Current salary for Emp 7
(13, 7, 62000.00, '2023-06-01', NULL),

-- Historical revisions for Emp 8 (Siddharth Joshi) - Highest Salary (98000)
(14, 8, 75000.00, '2019-01-01', '2021-12-31'),
(15, 8, 88000.00, '2022-01-01', '2023-12-31'),
(16, 8, 98000.00, '2024-01-01', NULL),

-- Current salary for Emp 9
(17, 9, 36000.00, '2023-07-01', NULL),

-- Historical revisions for Emp 10 (Vikram Malhotra)
(18, 10, 60000.00, '2021-05-01', '2023-04-30'),
(19, 10, 82000.00, '2023-05-01', NULL),

-- Current salary for Emp 11
(20, 11, 70000.00, '2022-11-01', NULL),

-- Current salary for Emp 12
(21, 12, 52000.00, '2023-03-01', NULL),

-- Current salary for Emp 13
(22, 13, 26000.00, '2024-02-01', NULL),

-- Historical revisions for Emp 14 (Rahul Varma)
(23, 14, 68000.00, '2020-09-01', '2023-03-31'),
(24, 14, 85000.00, '2023-04-01', NULL),

-- Current salary for Emp 15
(25, 15, 65000.00, '2022-08-01', NULL),

-- Current salary for Emp 16
(26, 16, 48000.00, '2023-04-01', NULL),

-- Current salary for Emp 17
(27, 17, 24000.00, '2024-03-01', NULL),

-- Historical revisions for Emp 18 (Balaji Natarajan)
(28, 18, 60000.00, '2021-01-01', '2023-06-30'),
(29, 18, 78000.00, '2023-07-01', NULL),

-- Current salary for Emp 19
(30, 19, 45000.00, '2023-05-01', NULL),

-- Current salary for Emp 20
(31, 20, 29000.00, '2023-10-01', NULL),

-- Current salary for Emp 21 (Preeti Soundar) - Lowest Salary (21000)
(32, 21, 21000.00, '2024-06-01', NULL),

-- Current salary for Emp 22
(33, 22, 54000.00, '2022-09-01', NULL),

-- Current salary for Emp 23
(34, 23, 38000.00, '2023-08-01', NULL),

-- Current salary for Emp 24
(35, 24, 32000.00, '2023-11-01', NULL),

-- Current salary for Emp 25
(36, 25, 23000.00, '2024-05-01', NULL);

-- Synchronize salary sequence
SELECT setval(pg_get_serial_sequence('salary', 'salary_id'), COALESCE(MAX(salary_id), 1)) FROM salary;

-- -----------------------------------------------------------------------------
-- 4. SEED PROJECTS (6 Core Projects)
-- -----------------------------------------------------------------------------
INSERT INTO projects (project_id, project_name, from_date, to_date) VALUES
(1, 'Dynamics 365', '2024-01-15', NULL),
(2, 'HR Management System', '2023-06-01', '2024-12-31'),
(3, 'Warehouse Management', '2024-03-01', NULL),
(4, 'Customer Portal', '2024-08-01', NULL),
(5, 'Finance Automation', '2025-02-01', NULL),
(6, 'Safety Management System', '2025-02-15', '2025-11-30');

-- Synchronize projects sequence
SELECT setval(pg_get_serial_sequence('projects', 'project_id'), COALESCE(MAX(project_id), 1)) FROM projects;

-- -----------------------------------------------------------------------------
-- 5. SEED PROJECT_EMPLOYEE (Allocations)
-- -----------------------------------------------------------------------------
INSERT INTO project_employee (project_employee_id, project_id, emp_id, from_date, to_date) VALUES
-- Dynamics 365 (Project 1)
(1, 1, 1, '2024-01-15', NULL),
(2, 1, 2, '2024-01-15', NULL),
(3, 1, 3, '2024-02-01', NULL),
(4, 1, 10, '2024-01-15', NULL),
(5, 1, 12, '2024-03-01', NULL),
(6, 1, 20, '2024-04-01', NULL),
(7, 1, 25, '2024-05-01', NULL),

-- HR Management System (Project 2 - Completed)
(8, 2, 2, '2023-06-01', '2024-12-31'),
(9, 2, 4, '2023-06-01', '2024-12-31'),
(10, 2, 7, '2023-08-01', '2024-12-31'),
(11, 2, 14, '2023-06-01', '2024-12-31'),
(12, 2, 22, '2023-09-01', '2024-12-31'),

-- Warehouse Management (Project 3 - Active)
(13, 3, 3, '2024-03-01', NULL),
(14, 3, 8, '2024-03-01', NULL),
(15, 3, 11, '2024-03-01', NULL),
(16, 3, 16, '2024-04-01', NULL),
(17, 3, 18, '2024-03-01', NULL),
(18, 3, 22, '2024-05-01', NULL),

-- Customer Portal (Project 4 - Active)
(19, 4, 5, '2024-08-01', NULL),
(20, 4, 6, '2024-08-01', NULL),
(21, 4, 10, '2024-08-01', NULL),
(22, 4, 13, '2024-09-01', NULL),
(23, 4, 15, '2024-08-01', NULL),
(24, 4, 19, '2024-08-01', NULL),
(25, 4, 23, '2024-09-01', NULL),

-- Finance Automation (Project 5 - Started Feb 2025, Active)
(26, 5, 1, '2025-02-01', NULL),
(27, 5, 6, '2025-02-01', NULL),
(28, 5, 7, '2025-02-01', NULL),
(29, 5, 8, '2025-02-01', NULL),
(30, 5, 14, '2025-02-01', NULL),
(31, 5, 24, '2025-02-01', NULL),

-- Safety Management System (Project 6 - Started Feb 2025, Planned/Ended)
(32, 6, 9, '2025-02-15', '2025-11-30'),
(33, 6, 11, '2025-02-15', '2025-11-30'),
(34, 6, 15, '2025-02-15', '2025-11-30'),
(35, 6, 17, '2025-02-15', '2025-11-30'),
(36, 6, 18, '2025-02-15', '2025-11-30'),
(37, 6, 21, '2025-02-15', '2025-11-30');

-- Synchronize project_employee sequence
SELECT setval(pg_get_serial_sequence('project_employee', 'project_employee_id'), COALESCE(MAX(project_employee_id), 1)) FROM project_employee;
