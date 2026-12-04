"""Create the tables, sample data and demo login accounts.

Usage (from the project folder):
    py -m database.init_db            # create tables + sample data if empty
    py -m database.init_db --no-seed  # create tables only
    py -m database.init_db --reset    # DROP everything first (deletes all data!)

Safe to run again: existing data is kept.
"""
import sys

from psycopg2 import sql

from database.connection import ROOT, Database
from database.repositories import UserRepository
from models import User

DROP_ALL = ("DROP TABLE IF EXISTS users, medical_records, appointments, nurses, doctors, "
            "patients CASCADE;")

# (username, password, role, (table, column, value, pk) of the record the account belongs to)
DEMO_USERS = [
    ("admin",     "Admin@2026",   "Admin",   None),
    ("dr.jalloh", "Doctor@2026",  "Doctor",  ("doctors", "license_no", "SL-MED-1001", "doctor_id")),
    ("nurse.bah", "Nurse@2026",   "Nurse",   ("nurses", "phone", "+23299000201", "nurse_id")),
    ("fatmata",   "Patient@2026", "Patient", ("patients", "phone", "+23276000001", "patient_id")),
]


def _lookup(cur, table, column, value, pk):
    cur.execute(sql.SQL("SELECT {} FROM {} WHERE {} = %s").format(
        sql.Identifier(pk), sql.Identifier(table), sql.Identifier(column)), (value,))
    row = cur.fetchone()
    return row[pk] if row else None


def seed_users(db):
    repo = UserRepository(db)
    if repo.count() > 0:
        print("Login accounts already exist - skipped.")
        return
    for username, password, role, link in DEMO_USERS:
        link_args = {}
        if link:
            table, column, value, pk = link
            with db.cursor() as cur:
                record_id = _lookup(cur, table, column, value, pk)
            if record_id is None:
                print(f"Skipped '{username}': the linked {role.lower()} record was not found.")
                continue
            link_args = {pk: record_id}
        repo.add(User.create(username, password, role, **link_args))
        print(f"  Created {role:<8} account  username: {username:<10} password: {password}")


def main(argv):
    db = Database()
    with db.cursor() as cur:
        if "--reset" in argv:
            cur.execute(DROP_ALL)
            print("Existing tables dropped.")
        cur.execute((ROOT / "schema.sql").read_text(encoding="utf-8"))
        print("Schema ready.")
        if "--no-seed" not in argv:
            cur.execute("SELECT COUNT(*) AS n FROM patients")
            if cur.fetchone()["n"] == 0:
                cur.execute((ROOT / "seed.sql").read_text(encoding="utf-8"))
                print("Sample data inserted.")
            else:
                print("Patients table is not empty - sample data skipped.")
    if "--no-seed" not in argv:
        print("Demo login accounts (change these for real use):")
        seed_users(db)


if __name__ == "__main__":
    main(sys.argv[1:])
