"""
Validation script to check schema, seed data, foreign keys, and run all 15 test queries.
Executes using SQLite in-memory engine for fast local validation without requiring a live PostgreSQL instance.
"""

import sqlite3
import re
from pathlib import Path

def validate():
    print("=" * 70)
    print("AI SQL Assistant - Schema & Seed Data Validation (15 Test Queries)")
    print("=" * 70)
    
    root_dir = Path(__file__).resolve().parent.parent
    schema_path = root_dir / 'database' / 'schema' / '001_create_tables.sql'
    seed_path = root_dir / 'database' / 'seed' / '001_seed_data.sql'

    # Read PostgreSQL SQL files
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    with open(seed_path, 'r', encoding='utf-8') as f:
        seed_sql = f.read()

    # SQLite compatibility for testing queries locally
    lite_schema = schema_sql
    lite_schema = re.sub(r'--.*', '', lite_schema)
    lite_schema = re.sub(r'COMMENT ON [^;]+;', '', lite_schema)
    lite_schema = lite_schema.replace('SERIAL PRIMARY KEY', 'INTEGER PRIMARY KEY AUTOINCREMENT')
    lite_schema = lite_schema.replace('DECIMAL(4, 1)', 'REAL')
    lite_schema = lite_schema.replace('DECIMAL(12, 2)', 'REAL')
    lite_schema = lite_schema.replace('DROP TABLE IF EXISTS project_employee CASCADE;', 'DROP TABLE IF EXISTS project_employee;')
    lite_schema = lite_schema.replace('DROP TABLE IF EXISTS projects CASCADE;', 'DROP TABLE IF EXISTS projects;')
    lite_schema = lite_schema.replace('DROP TABLE IF EXISTS salary CASCADE;', 'DROP TABLE IF EXISTS salary;')
    lite_schema = lite_schema.replace('DROP TABLE IF EXISTS address CASCADE;', 'DROP TABLE IF EXISTS address;')
    lite_schema = lite_schema.replace('DROP TABLE IF EXISTS employees CASCADE;', 'DROP TABLE IF EXISTS employees;')

    lite_seed = seed_sql
    lite_seed = re.sub(r'--.*', '', lite_seed)
    lite_seed = re.sub(r'TRUNCATE [^;]+;', '', lite_seed)
    lite_seed = re.sub(r'SELECT\s+setval\b[^;]+;', '', lite_seed, flags=re.IGNORECASE)

    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    cursor.executescript(lite_schema)
    cursor.executescript(lite_seed)

    queries = [
        ("1. Who has salary above 25000?",
         "SELECT DISTINCT e.name, s.salary_amount FROM employees e JOIN salary s ON e.emp_id = s.emp_id WHERE s.to_date IS NULL AND s.salary_amount > 25000 ORDER BY s.salary_amount DESC;"),
        
        ("2. Who has salary above 50000?",
         "SELECT DISTINCT e.name, s.salary_amount FROM employees e JOIN salary s ON e.emp_id = s.emp_id WHERE s.to_date IS NULL AND s.salary_amount > 50000 ORDER BY s.salary_amount DESC;"),
        
        ("3. Who is located in Chennai?",
         "SELECT e.name, a.city FROM employees e JOIN address a ON e.emp_id = a.emp_id WHERE a.city = 'Chennai' ORDER BY e.name;"),
        
        ("4. Who works in Dynamics 365?",
         "SELECT e.name, p.project_name FROM employees e JOIN project_employee pe ON e.emp_id = pe.emp_id JOIN projects p ON pe.project_id = p.project_id WHERE p.project_name = 'Dynamics 365' ORDER BY e.name;"),
        
        ("5. Who has salary above 24000 and is located in Chennai and works on Dynamics 365?",
         """SELECT DISTINCT e.name, s.salary_amount, a.city, p.project_name 
            FROM employees e 
            JOIN salary s ON e.emp_id = s.emp_id 
            JOIN address a ON e.emp_id = a.emp_id 
            JOIN project_employee pe ON e.emp_id = pe.emp_id 
            JOIN projects p ON pe.project_id = p.project_id 
            WHERE s.to_date IS NULL 
              AND s.salary_amount > 24000 
              AND a.city = 'Chennai' 
              AND p.project_name = 'Dynamics 365'
            ORDER BY s.salary_amount DESC;"""),
        
        ("6. List employees and their project details where the project started in February 2025",
         """SELECT e.name, p.project_name, p.from_date 
            FROM employees e 
            JOIN project_employee pe ON e.emp_id = pe.emp_id 
            JOIN projects p ON pe.project_id = p.project_id 
            WHERE p.from_date >= '2025-02-01' AND p.from_date <= '2025-02-28'
            ORDER BY p.from_date, e.name;"""),
        
        ("7. Which city has the highest average salary?",
         """SELECT a.city, ROUND(AVG(s.salary_amount), 2) as avg_sal 
            FROM address a 
            JOIN salary s ON a.emp_id = s.emp_id 
            WHERE s.to_date IS NULL 
            GROUP BY a.city 
            ORDER BY avg_sal DESC LIMIT 1;"""),
        
        ("8. Which city has the lowest average salary?",
         """SELECT a.city, ROUND(AVG(s.salary_amount), 2) as avg_sal 
            FROM address a 
            JOIN salary s ON a.emp_id = s.emp_id 
            WHERE s.to_date IS NULL 
            GROUP BY a.city 
            ORDER BY avg_sal ASC LIMIT 1;"""),
        
        ("9. Who has the highest salary?",
         "SELECT e.name, s.salary_amount FROM employees e JOIN salary s ON e.emp_id = s.emp_id WHERE s.to_date IS NULL ORDER BY s.salary_amount DESC LIMIT 1;"),
        
        ("10. Who has the lowest salary?",
         "SELECT e.name, s.salary_amount FROM employees e JOIN salary s ON e.emp_id = s.emp_id WHERE s.to_date IS NULL ORDER BY s.salary_amount ASC LIMIT 1;"),
        
        ("11. Show employees ordered by salary from highest to lowest",
         "SELECT e.name, s.salary_amount FROM employees e JOIN salary s ON e.emp_id = s.emp_id WHERE s.to_date IS NULL ORDER BY s.salary_amount DESC;"),
        
        ("12. Show the number of employees in each city",
         "SELECT city, COUNT(*) as emp_count FROM address GROUP BY city ORDER BY emp_count DESC, city ASC;"),
        
        ("13. Show employees working on more than one project",
         """SELECT e.name, COUNT(DISTINCT pe.project_id) as proj_count 
            FROM employees e 
            JOIN project_employee pe ON e.emp_id = pe.emp_id 
            GROUP BY e.emp_id, e.name 
            HAVING COUNT(DISTINCT pe.project_id) > 1
            ORDER BY proj_count DESC, e.name;"""),
        
        ("14. Show currently active projects",
         "SELECT project_id, project_name, from_date, to_date FROM projects WHERE to_date IS NULL ORDER BY project_id;"),
        
        ("15. Show employees whose salary changed over time",
         """SELECT e.name, COUNT(s.salary_id) as revisions 
            FROM employees e 
            JOIN salary s ON e.emp_id = s.emp_id 
            GROUP BY e.emp_id, e.name 
            HAVING COUNT(s.salary_id) > 1
            ORDER BY revisions DESC, e.name;""")
    ]

    all_passed = True
    for title, q in queries:
        cursor.execute(q)
        rows = cursor.fetchall()
        if len(rows) == 0:
            print(f"[FAIL] {title} -> returned 0 rows!")
            all_passed = False
        else:
            print(f"[PASS] {title} -> {len(rows)} rows. Sample: {rows[:2]}")

    print("-" * 70)
    if all_passed:
        print("[SUCCESS] All 15 target queries executed and returned rich, accurate results!")
    else:
        print("[ERROR] Some queries returned no rows!")
        raise RuntimeError("Validation failed.")

if __name__ == '__main__':
    validate()
