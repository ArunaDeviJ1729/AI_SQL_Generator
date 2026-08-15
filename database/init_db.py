#!/usr/bin/env python3
"""
Database Initialization Script for AI SQL Assistant.
Executes schema DDL (001_create_tables.sql) and seed data (001_seed_data.sql)
against the target PostgreSQL database using credentials from environment variables.
Supports both psycopg 3 (psycopg) and legacy psycopg2.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from project root or backend
ROOT_DIR = Path(__file__).resolve().parent.parent
dotenv_path = ROOT_DIR / ".env"
if not dotenv_path.exists():
    dotenv_path = ROOT_DIR / "backend" / ".env"
load_dotenv(dotenv_path)

DB_HOST = os.getenv("DATABASE_HOST") or os.getenv("POSTGRES_SERVER", "localhost")
DB_PORT = os.getenv("DATABASE_PORT") or os.getenv("POSTGRES_PORT", "5432")
DB_USER = os.getenv("DATABASE_USER") or os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("DATABASE_PASSWORD") or os.getenv("POSTGRES_PASSWORD", "postgres")
DB_NAME = os.getenv("DATABASE_NAME") or os.getenv("POSTGRES_DB", "ai_sql_assistant")
DATABASE_URL = os.getenv("DATABASE_URL")


def get_pg_driver():
    """Import psycopg (psycopg 3) or fallback to psycopg2."""
    try:
        import psycopg
        return psycopg, 3
    except ImportError:
        try:
            import psycopg2
            return psycopg2, 2
        except ImportError:
            return None, None


def ensure_database_exists():
    """Ensure the target database exists on PostgreSQL server; create it if missing."""
    driver, version = get_pg_driver()
    if not driver:
        return

    print(f"[*] Checking if database '{DB_NAME}' exists on {DB_HOST}:{DB_PORT} (user: {DB_USER})...")
    try:
        if version == 3:
            conn = driver.connect(
                host=DB_HOST,
                port=int(DB_PORT),
                user=DB_USER,
                password=DB_PASSWORD,
                dbname="postgres",
                connect_timeout=5,
                autocommit=True,
            )
        else:
            from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
            conn = driver.connect(
                host=DB_HOST,
                port=int(DB_PORT),
                user=DB_USER,
                password=DB_PASSWORD,
                dbname="postgres",
                connect_timeout=5,
            )
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)

        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s", (DB_NAME,))
        exists = cursor.fetchone()
        if not exists:
            print(f"[+] Creating database '{DB_NAME}'...")
            cursor.execute(f'CREATE DATABASE "{DB_NAME}"')
            print(f"[OK] Database '{DB_NAME}' created successfully.")
        else:
            print(f"[OK] Database '{DB_NAME}' already exists.")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"[!] Warning during root database check: {e}")
        print("[!] Will attempt direct connection to target database...")


def run_sql_file(conn, file_path: Path):
    """Execute all SQL statements in a file."""
    print(f"[*] Executing SQL file: {file_path.name}...")
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as f:
        sql_content = f.read()

    with conn.cursor() as cursor:
        cursor.execute(sql_content)
    conn.commit()
    print(f"[OK] Successfully executed {file_path.name}")


def main():
    print("=" * 70)
    print("AI SQL Assistant - PostgreSQL Database Setup & Seeder")
    print("=" * 70)
    print(f"Target Host: {DB_HOST}:{DB_PORT}")
    print(f"Database:    {DB_NAME}")
    print(f"User:        {DB_USER}")
    print("-" * 70)

    driver, version = get_pg_driver()
    if not driver:
        print("[ERROR] No PostgreSQL driver found. Please run: pip install 'psycopg[binary]>=3.2.0'", file=sys.stderr)
        sys.exit(1)

    print(f"[*] Using PostgreSQL driver: psycopg (version {version})")

    ensure_database_exists()

    schema_file = ROOT_DIR / "database" / "schema" / "001_create_tables.sql"
    seed_file = ROOT_DIR / "database" / "seed" / "001_seed_data.sql"

    try:
        conn = driver.connect(
            host=DB_HOST,
            port=int(DB_PORT),
            user=DB_USER,
            password=DB_PASSWORD,
            dbname=DB_NAME,
            connect_timeout=5,
        )

        # Run schema creation
        run_sql_file(conn, schema_file)

        # Run seed data insertion
        run_sql_file(conn, seed_file)

        # Row counts validation
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM employees;")
            emp_count = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM address;")
            addr_count = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM salary;")
            sal_count = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM projects;")
            proj_count = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM project_employee;")
            pe_count = cur.fetchone()[0]

            print("-" * 70)
            print("[OK] Database initialization and seeding complete!")
            print(f"    - employees:        {emp_count} rows")
            print(f"    - address:          {addr_count} rows")
            print(f"    - salary:           {sal_count} rows")
            print(f"    - projects:         {proj_count} rows")
            print(f"    - project_employee: {pe_count} rows")
            print("-" * 70)

        conn.close()
    except Exception as e:
        print(f"[ERROR] Error connecting or initializing PostgreSQL database: {e}", file=sys.stderr)
        print("\nNote: Make sure PostgreSQL service is running and credentials in .env are correct.")
        print(f"Host: {DB_HOST}, Port: {DB_PORT}, DB: {DB_NAME}, User: {DB_USER}")
        sys.exit(1)


if __name__ == "__main__":
    main()
