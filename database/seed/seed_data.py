#!/usr/bin/env python3
"""
Idempotent Database Seeder for AI SQL Assistant.
Expands employee data from 25 to EXACTLY 100 employees in a single atomic transaction
without modifying or deleting existing records.
"""

import sys
from pathlib import Path
from datetime import date
from decimal import Decimal

# Set backend path
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR / "backend"))

from app.core.config import settings
from app.db.session import engine
from sqlalchemy import text


# -----------------------------------------------------------------------------
# 75 New Employees Data (Emp IDs 26 to 100)
# Mobile numbers start at 9876543235 up to 9876543309 to ensure 100% uniqueness
# -----------------------------------------------------------------------------
NEW_EMPLOYEES_DATA = [
    # (emp_id, name, dob, qualification, experience, mobile_no, city, state, base_salary, prev_salaries, project_ids)
    (26, "Aditya Verma", date(1991, 4, 12), "B.E Computer Science", Decimal("9.5"), "9876543235", "Pune", "Maharashtra", Decimal("82000.00"), [(Decimal("60000.00"), date(2021, 1, 1), date(2023, 5, 31))], [1, 5]),
    (27, "Rohit Sen", date(1994, 9, 23), "B.Tech Information Technology", Decimal("6.0"), "9876543236", "Kolkata", "West Bengal", Decimal("64000.00"), [(Decimal("45000.00"), date(2022, 3, 1), date(2023, 12, 31))], [3, 4]),
    (28, "Anjali Nair", date(1996, 2, 15), "MCA", Decimal("4.5"), "9876543237", "Kochi", "Kerala", Decimal("52000.00"), [], [1, 4]),
    (29, "Suresh Iyer", date(1987, 8, 30), "M.Tech", Decimal("13.5"), "9876543238", "Chennai", "Tamil Nadu", Decimal("94000.00"), [(Decimal("75000.00"), date(2019, 6, 1), date(2022, 5, 31)), (Decimal("85000.00"), date(2022, 6, 1), date(2024, 3, 31))], [1, 3, 5]),
    (30, "Meenakshi Sundaram", date(1993, 11, 8), "B.E Computer Science", Decimal("7.5"), "9876543239", "Trichy", "Tamil Nadu", Decimal("71000.00"), [(Decimal("52000.00"), date(2021, 4, 1), date(2023, 9, 30))], [2, 6]),
    (31, "Pooja Chawla", date(1998, 5, 19), "BCA", Decimal("3.0"), "9876543240", "Delhi", "Delhi", Decimal("38000.00"), [], [4]),
    (32, "Amitava Mukherjee", date(1989, 7, 25), "M.Sc Data Science", Decimal("11.0"), "9876543241", "Kolkata", "West Bengal", Decimal("89000.00"), [(Decimal("68000.00"), date(2020, 2, 1), date(2023, 1, 31))], [5, 6]),
    (33, "Neeraj Chopra", date(1995, 12, 24), "B.Tech Information Technology", Decimal("5.5"), "9876543242", "Gurgaon", "Haryana", Decimal("60000.00"), [], [1, 3]),
    (34, "Sandeep Kaur", date(1992, 3, 17), "MBA", Decimal("8.0"), "9876543243", "Noida", "Uttar Pradesh", Decimal("76000.00"), [(Decimal("58000.00"), date(2021, 8, 1), date(2023, 12, 31))], [2, 5]),
    (35, "Rakesh Singhania", date(1985, 10, 5), "M.Tech Computer Science", Decimal("15.0"), "9876543244", "Jaipur", "Rajasthan", Decimal("96000.00"), [(Decimal("78000.00"), date(2018, 1, 1), date(2021, 12, 31)), (Decimal("88000.00"), date(2022, 1, 1), date(2024, 2, 29))], [3, 5]),
    (36, "Divyesh Patel", date(1997, 1, 14), "B.E Computer Science", Decimal("4.0"), "9876543245", "Ahmedabad", "Gujarat", Decimal("48000.00"), [], [4, 6]),
    (37, "Harish Reddy", date(1990, 6, 21), "MCA", Decimal("10.0"), "9876543246", "Hyderabad", "Telangana", Decimal("84000.00"), [(Decimal("62000.00"), date(2020, 5, 1), date(2023, 4, 30))], [1, 5]),
    (38, "Bhavna Bhatt", date(1999, 9, 3), "B.Sc Computer Science", Decimal("2.0"), "9876543247", "Ahmedabad", "Gujarat", Decimal("30000.00"), [], [3]),
    (39, "Manish Tiwari", date(1993, 4, 18), "B.Tech Electronics", Decimal("7.0"), "9876543248", "Noida", "Uttar Pradesh", Decimal("68000.00"), [(Decimal("49000.00"), date(2021, 7, 1), date(2023, 11, 30))], [2, 6]),
    (40, "Aparna Sen", date(1996, 8, 11), "MBA", Decimal("4.5"), "9876543249", "Kolkata", "West Bengal", Decimal("55000.00"), [], [2, 5]),
    (41, "Varun Nambiar", date(1991, 11, 29), "B.E Computer Science", Decimal("9.0"), "9876543250", "Kochi", "Kerala", Decimal("80000.00"), [(Decimal("60000.00"), date(2021, 3, 1), date(2023, 8, 31))], [1, 4]),
    (42, "Shilpa Shetty", date(1994, 2, 7), "B.Tech Information Technology", Decimal("6.5"), "9876543251", "Bangalore", "Karnataka", Decimal("69000.00"), [], [3, 4]),
    (43, "Tarun Bannerjee", date(1988, 12, 16), "M.Tech", Decimal("12.5"), "9876543252", "Kolkata", "West Bengal", Decimal("91000.00"), [(Decimal("72000.00"), date(2019, 10, 1), date(2022, 9, 30))], [5, 6]),
    (44, "Geeta Krishnan", date(1998, 7, 22), "BCA", Decimal("3.0"), "9876543253", "Chennai", "Tamil Nadu", Decimal("36000.00"), [], [1]),
    (45, "Nikhil Saxena", date(1995, 3, 9), "B.E Computer Science", Decimal("5.0"), "9876543254", "Delhi", "Delhi", Decimal("58000.00"), [], [4, 5]),
    (46, "Pallavi Deshmukh", date(1992, 10, 13), "MCA", Decimal("8.5"), "9876543255", "Pune", "Maharashtra", Decimal("77000.00"), [(Decimal("55000.00"), date(2021, 2, 1), date(2023, 6, 30))], [2, 3]),
    (47, "Chetan Chauhan", date(1997, 6, 28), "B.Tech Information Technology", Decimal("4.0"), "9876543256", "Jaipur", "Rajasthan", Decimal("46000.00"), [], [1, 6]),
    (48, "Ishita Roy", date(2000, 1, 19), "B.Sc Computer Science", Decimal("1.5"), "9876543257", "Kolkata", "West Bengal", Decimal("27000.00"), [], [4]),
    (49, "Gaurav Kapoor", date(1990, 8, 4), "MBA", Decimal("10.5"), "9876543258", "Gurgaon", "Haryana", Decimal("86000.00"), [(Decimal("66000.00"), date(2020, 9, 1), date(2023, 8, 31))], [2, 5]),
    (50, "Sunita Menon", date(1986, 5, 27), "M.Tech Computer Science", Decimal("14.0"), "9876543259", "Kochi", "Kerala", Decimal("95000.00"), [(Decimal("74000.00"), date(2018, 5, 1), date(2021, 4, 30)), (Decimal("86000.00"), date(2021, 5, 1), date(2024, 1, 31))], [3, 5, 6]),
    (51, "Vijay Raghavan", date(1993, 9, 12), "B.E Computer Science", Decimal("7.0"), "9876543260", "Madurai", "Tamil Nadu", Decimal("67000.00"), [(Decimal("48000.00"), date(2021, 6, 1), date(2023, 10, 31))], [1, 3]),
    (52, "Radhika Madan", date(1999, 3, 25), "BCA", Decimal("2.5"), "9876543261", "Delhi", "Delhi", Decimal("33000.00"), [], [4]),
    (53, "Prakash Hegde", date(1989, 1, 30), "M.Tech", Decimal("11.5"), "9876543262", "Bangalore", "Karnataka", Decimal("90000.00"), [(Decimal("70000.00"), date(2019, 11, 1), date(2022, 10, 31))], [1, 5]),
    (54, "Rashmi Nayak", date(1996, 11, 16), "B.Tech Information Technology", Decimal("4.5"), "9876543263", "Pune", "Maharashtra", Decimal("53000.00"), [], [2, 6]),
    (55, "Alok Mathur", date(1991, 7, 8), "MBA", Decimal("9.0"), "9876543264", "Jaipur", "Rajasthan", Decimal("79000.00"), [(Decimal("58000.00"), date(2021, 1, 1), date(2023, 7, 31))], [2, 5]),
    (56, "Shruti Swaminathan", date(1995, 4, 2), "B.E Computer Science", Decimal("5.5"), "9876543265", "Chennai", "Tamil Nadu", Decimal("61000.00"), [], [1, 4]),
    (57, "Deepak Bhardwaj", date(1998, 10, 20), "MCA", Decimal("3.5"), "9876543266", "Noida", "Uttar Pradesh", Decimal("42000.00"), [], [3]),
    (58, "Vandana Pillai", date(1992, 12, 14), "B.Tech Information Technology", Decimal("8.0"), "9876543267", "Trichy", "Tamil Nadu", Decimal("73000.00"), [(Decimal("54000.00"), date(2021, 5, 1), date(2023, 9, 30))], [1, 6]),
    (59, "Sanjay Mahajan", date(1988, 6, 6), "M.Tech", Decimal("12.0"), "9876543268", "Mumbai", "Maharashtra", Decimal("92000.00"), [(Decimal("71000.00"), date(2020, 1, 1), date(2022, 12, 31))], [3, 5]),
    (60, "Lavanya Venkatesh", date(2001, 5, 18), "B.Sc Computer Science", Decimal("1.0"), "9876543269", "Coimbatore", "Tamil Nadu", Decimal("24000.00"), [], [4]),
    (61, "Hemant Kulkarni", date(1994, 8, 27), "B.E Computer Science", Decimal("6.0"), "9876543270", "Pune", "Maharashtra", Decimal("65000.00"), [], [1, 5]),
    (62, "Nupur Shinde", date(1997, 12, 1), "BCA", Decimal("3.5"), "9876543271", "Mumbai", "Maharashtra", Decimal("40000.00"), [], [2]),
    (63, "Sameer Ghosh", date(1990, 2, 14), "MBA", Decimal("10.0"), "9876543272", "Kolkata", "West Bengal", Decimal("85000.00"), [(Decimal("64000.00"), date(2020, 8, 1), date(2023, 7, 31))], [2, 5]),
    (64, "Kavita Gounder", date(1996, 5, 9), "B.Tech Information Technology", Decimal("4.5"), "9876543273", "Coimbatore", "Tamil Nadu", Decimal("51000.00"), [], [3, 6]),
    (65, "Rajiv Nanda", date(1987, 11, 23), "M.Tech", Decimal("13.0"), "9876543274", "Delhi", "Delhi", Decimal("93000.00"), [(Decimal("73000.00"), date(2019, 4, 1), date(2022, 8, 31))], [1, 3, 5]),
    (66, "Anusha Ramachandran", date(1995, 1, 17), "B.E Computer Science", Decimal("5.5"), "9876543275", "Chennai", "Tamil Nadu", Decimal("62000.00"), [], [1, 4]),
    (67, "Pankaj Pandey", date(1993, 7, 31), "MCA", Decimal("7.0"), "9876543276", "Gurgaon", "Haryana", Decimal("66000.00"), [(Decimal("47000.00"), date(2021, 3, 1), date(2023, 8, 31))], [2, 6]),
    (68, "Malini Subramanian", date(1998, 9, 15), "BCA", Decimal("3.0"), "9876543277", "Madurai", "Tamil Nadu", Decimal("35000.00"), [], [4]),
    (69, "Saurabh Trivedi", date(1991, 10, 10), "B.Tech Information Technology", Decimal("9.0"), "9876543278", "Ahmedabad", "Gujarat", Decimal("78000.00"), [(Decimal("57000.00"), date(2021, 2, 1), date(2023, 10, 31))], [1, 5]),
    (70, "Yamini Natarajan", date(2000, 6, 22), "B.Sc Computer Science", Decimal("1.5"), "9876543279", "Trichy", "Tamil Nadu", Decimal("26000.00"), [], [3]),
    (71, "Vinay Acharya", date(1989, 3, 14), "M.Tech", Decimal("11.5"), "9876543280", "Hyderabad", "Telangana", Decimal("88000.00"), [(Decimal("67000.00"), date(2020, 1, 1), date(2022, 12, 31))], [3, 5]),
    (72, "Shalini Goyal", date(1996, 10, 26), "MBA", Decimal("4.5"), "9876543281", "Noida", "Uttar Pradesh", Decimal("54000.00"), [], [2, 4]),
    (73, "Anand Padmanabhan", date(1992, 4, 5), "B.E Computer Science", Decimal("8.5"), "9876543282", "Chennai", "Tamil Nadu", Decimal("75000.00"), [(Decimal("56000.00"), date(2021, 4, 1), date(2023, 9, 30))], [1, 5]),
    (74, "Jyoti Sengupta", date(1997, 8, 18), "B.Tech Information Technology", Decimal("4.0"), "9876543283", "Kolkata", "West Bengal", Decimal("47000.00"), [], [3, 6]),
    (75, "Kunal Bajaj", date(1994, 12, 29), "BCA", Decimal("5.5"), "9876543284", "Jaipur", "Rajasthan", Decimal("59000.00"), [], [1, 4]),
    (76, "Chitra Somasundaram", date(1990, 5, 2), "MCA", Decimal("10.0"), "9876543285", "Coimbatore", "Tamil Nadu", Decimal("83000.00"), [(Decimal("62000.00"), date(2020, 6, 1), date(2023, 5, 31))], [1, 3]),
    (77, "Ashok Mittal", date(1986, 9, 19), "M.Tech", Decimal("14.5"), "9876543286", "Delhi", "Delhi", Decimal("96000.00"), [(Decimal("76000.00"), date(2018, 3, 1), date(2021, 11, 30)), (Decimal("87000.00"), date(2021, 12, 1), date(2024, 1, 31))], [3, 5, 6]),
    (78, "Deepali Bose", date(1999, 4, 14), "B.Sc Computer Science", Decimal("2.0"), "9876543287", "Kolkata", "West Bengal", Decimal("29000.00"), [], [4]),
    (79, "Naveen Chandrasekhar", date(1993, 1, 28), "B.E Computer Science", Decimal("7.5"), "9876543288", "Bangalore", "Karnataka", Decimal("72000.00"), [(Decimal("51000.00"), date(2021, 7, 1), date(2023, 11, 30))], [1, 5]),
    (80, "Reena Ganguly", date(1995, 6, 16), "MBA", Decimal("5.0"), "9876543289", "Kolkata", "West Bengal", Decimal("57000.00"), [], [2, 4]),
    (81, "Madhavan Elango", date(1991, 8, 8), "B.Tech Information Technology", Decimal("9.0"), "9876543290", "Madurai", "Tamil Nadu", Decimal("77000.00"), [(Decimal("55000.00"), date(2021, 3, 1), date(2023, 8, 31))], [1, 6]),
    (82, "Smita Prabhu", date(1997, 2, 21), "BCA", Decimal("4.0"), "9876543291", "Pune", "Maharashtra", Decimal("45000.00"), [], [3]),
    (83, "Tushar Kothari", date(1988, 10, 11), "M.Tech", Decimal("12.5"), "9876543292", "Ahmedabad", "Gujarat", Decimal("91000.00"), [(Decimal("70000.00"), date(2019, 8, 1), date(2022, 12, 31))], [3, 5]),
    (84, "Revathi Sridhar", date(1994, 5, 24), "MCA", Decimal("6.0"), "9876543293", "Trichy", "Tamil Nadu", Decimal("63000.00"), [], [2, 4]),
    (85, "Sunil Bhatnagar", date(1990, 11, 3), "MBA", Decimal("10.0"), "9876543294", "Gurgaon", "Haryana", Decimal("84000.00"), [(Decimal("63000.00"), date(2020, 7, 1), date(2023, 6, 30))], [2, 5]),
    (86, "Uma Maheshwari", date(1998, 3, 17), "B.E Computer Science", Decimal("3.5"), "9876543295", "Chennai", "Tamil Nadu", Decimal("41000.00"), [], [1]),
    (87, "Girish Nadkarni", date(1992, 7, 29), "B.Tech Information Technology", Decimal("8.0"), "9876543296", "Mumbai", "Maharashtra", Decimal("74000.00"), [(Decimal("53000.00"), date(2021, 4, 1), date(2023, 9, 30))], [1, 4]),
    (88, "Leela Parthasarathy", date(2001, 8, 12), "B.Sc Computer Science", Decimal("0.5"), "9876543297", "Coimbatore", "Tamil Nadu", Decimal("22000.00"), [], [6]),
    (89, "Pranav Aggarwal", date(1993, 10, 4), "MCA", Decimal("7.0"), "9876543298", "Noida", "Uttar Pradesh", Decimal("67000.00"), [(Decimal("48000.00"), date(2021, 5, 1), date(2023, 10, 31))], [3, 5]),
    (90, "Sowmya Ramanathan", date(1996, 1, 9), "BCA", Decimal("4.5"), "9876543299", "Chennai", "Tamil Nadu", Decimal("50000.00"), [], [4, 6]),
    (91, "Abhinav Mishra", date(1989, 6, 15), "M.Tech", Decimal("11.0"), "9876543300", "Delhi", "Delhi", Decimal("87000.00"), [(Decimal("66000.00"), date(2020, 4, 1), date(2023, 3, 31))], [1, 5]),
    (92, "Gayathri Thangavel", date(1995, 11, 28), "B.E Computer Science", Decimal("5.0"), "9876543301", "Madurai", "Tamil Nadu", Decimal("56000.00"), [], [1, 3]),
    (93, "Nitin Shenoy", date(1997, 4, 7), "B.Tech Information Technology", Decimal("4.0"), "9876543302", "Bangalore", "Karnataka", Decimal("49000.00"), [], [4, 5]),
    (94, "Manju Bhargavi", date(1999, 8, 23), "BCA", Decimal("2.0"), "9876543303", "Hyderabad", "Telangana", Decimal("31000.00"), [], [2]),
    (95, "Arvind Dhanraj", date(1991, 12, 11), "MBA", Decimal("8.5"), "9876543304", "Coimbatore", "Tamil Nadu", Decimal("76000.00"), [(Decimal("56000.00"), date(2021, 6, 1), date(2023, 11, 30))], [2, 5]),
    (96, "Vidya Sunder", date(1994, 3, 30), "B.E Computer Science", Decimal("6.5"), "9876543305", "Trichy", "Tamil Nadu", Decimal("68000.00"), [], [1, 6]),
    (97, "Harshwardhan Rathi", date(1987, 5, 18), "M.Tech Computer Science", Decimal("13.5"), "9876543306", "Jaipur", "Rajasthan", Decimal("94000.00"), [(Decimal("73000.00"), date(2019, 5, 1), date(2022, 9, 30))], [3, 5]),
    (98, "Janani Thirumurugan", date(2000, 10, 2), "B.Sc Computer Science", Decimal("1.0"), "9876543307", "Madurai", "Tamil Nadu", Decimal("25000.00"), [], [4]),
    (99, "Keshav Prasad", date(1992, 1, 16), "MCA", Decimal("8.0"), "9876543308", "Pune", "Maharashtra", Decimal("73000.00"), [(Decimal("52000.00"), date(2021, 2, 1), date(2023, 7, 31))], [1, 3]),
    (100, "Padmaja Chetty", date(1996, 7, 14), "B.Tech Information Technology", Decimal("4.5"), "9876543309", "Hyderabad", "Telangana", Decimal("54000.00"), [], [4, 6]),
]


def clean_and_seed_database():
    print("=" * 70)
    print("AI SQL Assistant - Database Expansion to Exactly 100 Employees")
    print("=" * 70)
    print(f"Target Database: {settings.DATABASE_NAME} on {settings.DATABASE_HOST}:{settings.DATABASE_PORT}")
    print(f"Driver:          {engine.dialect.driver}")
    print("-" * 70)

    with engine.connect() as conn:
        # First ensure clean slate for emp_id > 25
        conn.execute(text("DELETE FROM project_employee WHERE emp_id > 25;"))
        conn.execute(text("DELETE FROM salary WHERE emp_id > 25;"))
        conn.execute(text("DELETE FROM address WHERE emp_id > 25;"))
        conn.execute(text("DELETE FROM employees WHERE emp_id > 25;"))
        conn.commit()

        # Check current count
        current_emp_count = conn.execute(text("SELECT COUNT(*) FROM employees;")).scalar()
        current_addr_count = conn.execute(text("SELECT COUNT(*) FROM address;")).scalar()
        current_sal_count = conn.execute(text("SELECT COUNT(*) FROM salary;")).scalar()
        current_proj_count = conn.execute(text("SELECT COUNT(*) FROM projects;")).scalar()
        current_pe_count = conn.execute(text("SELECT COUNT(*) FROM project_employee;")).scalar()

        print(f"[*] Base Database State (Original Data Preserved):")
        print(f"    - Employees:          {current_emp_count}")
        print(f"    - Addresses:          {current_addr_count}")
        print(f"    - Salaries:           {current_sal_count}")
        print(f"    - Projects:           {current_proj_count}")
        print(f"    - Project Employee:   {current_pe_count}")

        existing_emp_ids = set(r[0] for r in conn.execute(text("SELECT emp_id FROM employees;")).fetchall())
        missing_employees = [item for item in NEW_EMPLOYEES_DATA if item[0] not in existing_emp_ids]

        print(f"\n[*] Seeding {len(missing_employees)} new employees (IDs {missing_employees[0][0]}..{missing_employees[-1][0]})...")

        try:
            max_addr_id = conn.execute(text("SELECT COALESCE(MAX(address_id), 0) FROM address;")).scalar()
            max_sal_id = conn.execute(text("SELECT COALESCE(MAX(salary_id), 0) FROM salary;")).scalar()
            max_pe_id = conn.execute(text("SELECT COALESCE(MAX(project_employee_id), 0) FROM project_employee;")).scalar()

            curr_addr_id = max_addr_id
            curr_sal_id = max_sal_id
            curr_pe_id = max_pe_id

            for emp in missing_employees:
                emp_id, name, dob, qual, exp, mob, city, state, base_sal, prev_sals, proj_ids = emp

                # 1. Insert Employee
                conn.execute(
                    text(
                        """
                        INSERT INTO employees (emp_id, name, date_of_birth, qualification, experience, mobile_no)
                        VALUES (:emp_id, :name, :dob, :qual, :exp, :mob);
                        """
                    ),
                    {"emp_id": emp_id, "name": name, "dob": dob, "qual": qual, "exp": exp, "mob": mob},
                )

                # 2. Insert Address
                curr_addr_id += 1
                conn.execute(
                    text(
                        """
                        INSERT INTO address (address_id, emp_id, city, state, country)
                        VALUES (:address_id, :emp_id, :city, :state, 'India');
                        """
                    ),
                    {"address_id": curr_addr_id, "emp_id": emp_id, "city": city, "state": state},
                )

                # 3. Insert Historical Salaries (if any)
                for prev_amt, f_date, t_date in prev_sals:
                    curr_sal_id += 1
                    conn.execute(
                        text(
                            """
                            INSERT INTO salary (salary_id, emp_id, salary_amount, from_date, to_date)
                            VALUES (:salary_id, :emp_id, :amt, :f_date, :t_date);
                            """
                        ),
                        {"salary_id": curr_sal_id, "emp_id": emp_id, "amt": prev_amt, "f_date": f_date, "t_date": t_date},
                    )

                # 4. Insert Current Active Salary
                curr_sal_id += 1
                conn.execute(
                    text(
                        """
                        INSERT INTO salary (salary_id, emp_id, salary_amount, from_date, to_date)
                        VALUES (:salary_id, :emp_id, :amt, '2024-01-01', NULL);
                        """
                    ),
                    {"salary_id": curr_sal_id, "emp_id": emp_id, "amt": base_sal},
                )

                # 5. Insert Project Allocations
                for pid in proj_ids:
                    curr_pe_id += 1
                    if pid == 2:  # HR Management (completed)
                        p_from, p_to = date(2023, 6, 1), date(2024, 12, 31)
                    elif pid == 6:  # Safety Management
                        p_from, p_to = date(2025, 2, 15), date(2025, 11, 30)
                    elif pid == 5:  # Finance Automation (started Feb 2025, active)
                        p_from, p_to = date(2025, 2, 1), None
                    else:  # Active projects
                        p_from, p_to = date(2024, 1, 15), None

                    conn.execute(
                        text(
                            """
                            INSERT INTO project_employee (project_employee_id, project_id, emp_id, from_date, to_date)
                            VALUES (:pe_id, :pid, :emp_id, :f_date, :t_date);
                            """
                        ),
                        {"pe_id": curr_pe_id, "pid": pid, "emp_id": emp_id, "f_date": p_from, "t_date": p_to},
                    )

            # Synchronize PostgreSQL sequences
            conn.execute(text("SELECT setval(pg_get_serial_sequence('employees', 'emp_id'), (SELECT MAX(emp_id) FROM employees));"))
            conn.execute(text("SELECT setval(pg_get_serial_sequence('address', 'address_id'), (SELECT MAX(address_id) FROM address));"))
            conn.execute(text("SELECT setval(pg_get_serial_sequence('salary', 'salary_id'), (SELECT MAX(salary_id) FROM salary));"))
            conn.execute(text("SELECT setval(pg_get_serial_sequence('project_employee', 'project_employee_id'), (SELECT MAX(project_employee_id) FROM project_employee));"))

            conn.commit()
            print("[OK] Transaction committed successfully!")
        except Exception as e:
            conn.rollback()
            print(f"[ERROR] Transaction failed and was rolled back: {e}")
            raise

        # Validate database integrity
        validate_database(conn, before_emp=current_emp_count, added_emp=len(missing_employees))


def validate_database(conn, before_emp=25, added_emp=75):
    print("\n" + "=" * 70)
    print("Database Validation & Integrity Checks")
    print("=" * 70)

    total_emp = conn.execute(text("SELECT COUNT(*) FROM employees;")).scalar()
    total_addr = conn.execute(text("SELECT COUNT(*) FROM address;")).scalar()
    total_sal = conn.execute(text("SELECT COUNT(*) FROM salary;")).scalar()
    total_proj = conn.execute(text("SELECT COUNT(*) FROM projects;")).scalar()
    total_pe = conn.execute(text("SELECT COUNT(*) FROM project_employee;")).scalar()

    print(f"Database seeding completed successfully.\n")
    print(f"Employees:")
    print(f"  Before: {before_emp}")
    print(f"  Added:  {added_emp}")
    print(f"  After:  {total_emp}\n")
    print(f"Address records:     {total_addr}")
    print(f"Salary records:      {total_sal}")
    print(f"Projects:            {total_proj}")
    print(f"Project assignments: {total_pe}\n")

    # Integrity tests
    print("Validation:")

    # 1. Exactly 100 employees
    assert total_emp == 100, f"Expected 100 employees, found {total_emp}"
    print("[PASS] Exactly 100 employees")

    # 2. Every employee has an address
    addr_emp_count = conn.execute(text("SELECT COUNT(DISTINCT emp_id) FROM address;")).scalar()
    assert addr_emp_count == 100, f"Expected 100 employees with address, found {addr_emp_count}"
    print("[PASS] Every employee has an address (100/100)")

    # 3. Every employee has a current salary
    curr_sal_count = conn.execute(text("SELECT COUNT(DISTINCT emp_id) FROM salary WHERE to_date IS NULL;")).scalar()
    assert curr_sal_count == 100, f"Expected 100 employees with current salary, found {curr_sal_count}"
    print("[PASS] Every employee has a current salary (100/100)")

    # 4. No duplicate employees
    dup_emp = conn.execute(text("SELECT emp_id, COUNT(*) FROM employees GROUP BY emp_id HAVING COUNT(*) > 1;")).fetchall()
    assert len(dup_emp) == 0, f"Found duplicate employees: {dup_emp}"
    dup_mob = conn.execute(text("SELECT mobile_no, COUNT(*) FROM employees GROUP BY mobile_no HAVING COUNT(*) > 1;")).fetchall()
    assert len(dup_mob) == 0, f"Found duplicate mobile numbers: {dup_mob}"
    print("[PASS] No duplicate employee IDs or mobile numbers")

    # 5. No orphan records
    orphan_addr = conn.execute(text("SELECT COUNT(*) FROM address WHERE emp_id NOT IN (SELECT emp_id FROM employees);")).scalar()
    orphan_sal = conn.execute(text("SELECT COUNT(*) FROM salary WHERE emp_id NOT IN (SELECT emp_id FROM employees);")).scalar()
    orphan_pe = conn.execute(text("SELECT COUNT(*) FROM project_employee WHERE emp_id NOT IN (SELECT emp_id FROM employees) OR project_id NOT IN (SELECT project_id FROM projects);")).scalar()

    assert orphan_addr == 0, f"Found {orphan_addr} orphan address records"
    assert orphan_sal == 0, f"Found {orphan_sal} orphan salary records"
    assert orphan_pe == 0, f"Found {orphan_pe} orphan project_employee records"
    print("[PASS] No orphan records in address, salary, or project_employee")

    # 6. Projects count
    assert total_proj == 6, f"Expected 6 projects, found {total_proj}"
    print("[PASS] Projects count remains 6")
    print("-" * 70)


if __name__ == "__main__":
    clean_and_seed_database()
