# Hospital Patient Record System

A desktop application for managing patients, doctors, nurses, appointments and medical
records in a hospital or clinic. Built for **PROG211 - Object-Oriented Programming 1**
(Limkokwing University, Sierra Leone) with **Python OOP, PostgreSQL and PyQt6**, following
**Digital Public Goods (DPG)** standards.

## Features
- **Login by department** (Doctor, Nurse, Patient, Admin), each with its own password and permissions
- Add, update, delete, search and view patients, doctors, nurses, appointments and medical records
- Doctors cannot be double-booked (enforced by the database)
- Records cannot be deleted if other records depend on them (patient history is protected)
- Export any table to CSV (open, portable data)
- Accessible interface: high-contrast colours, large text, keyboard navigation, tooltips

## Project structure
```
main.py              Application entry point (PyQt6)
demo.py              Console demo of every OOP concept (no database needed)
schema.sql           PostgreSQL schema
seed.sql             Fictional sample data
models/              Classes: Entity, Person (abstract), Patient, Doctor, Nurse,
                     Appointment, MedicalRecord, User, Auditable (mixin)
services/            registry.py (in-memory dictionary storage), auth.py (login + lock-out),
                     security.py (password hashing), permissions.py (role-based access)
database/            connection.py, repositories.py (all SQL), init_db.py, create_user.py
gui/                 PyQt6 window, reusable CRUD tab, stylesheet
tests/               Unit tests (python -m unittest discover -s tests -t .)
```

## Requirements
- Python 3.10 or newer
- PostgreSQL 13 or newer

## Setup
```bash
# 1. Install dependencies
python -m venv .venv
.venv\Scripts\activate          # Windows   (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt

# 2. Create the database
createdb -U postgres hospital_db      # or create it in pgAdmin

# 3. Configure the connection
copy .env.example .env                # Linux/macOS: cp .env.example .env
#    then edit .env and set DB_PASSWORD

# 4. Create tables and sample data
python -m database.init_db            # also creates the demo login accounts; add --no-seed for empty tables, --reset to start over
#    (alternative: psql -d hospital_db -f schema.sql  and  -f seed.sql)

# 5. Run
python main.py
```

## Example usage
Console demo (no database required):
```
$ python demo.py
Instance method  : 750.0
Static method    : True False
Setter rejected '12' -> Phone must be 7-15 digits, e.g. +23276123456.
MRO of Doctor: Doctor -> Person -> Entity -> ABC -> Auditable -> object
[DOCTOR]
Dr. Sorie Jalloh - Cardiology | Licence: SL-MED-1001 | Fee: 250.00
```
GUI: open **Patients**, fill in the form (e.g. First name `Fatmata`, Last name `Kamara`,
Phone `+23276000001`), press **Add**; the record appears in the table. Select a row to edit
it, then **Update** or **Delete**.

## Login and roles
Run `py main.py`, choose your **department**, then enter username and password.
`python -m database.init_db` creates these **demo accounts** (for testing only; change or delete
them before real use):

| Department | Username | Password | Can do |
|---|---|---|---|
| Admin | `admin` | `Admin@2026` | Everything, including Doctors and Nurses records |
| Doctor | `dr.jalloh` | `Doctor@2026` | Patients (add/edit), Appointments (full), Medical Records (add/edit) |
| Nurse | `nurse.bah` | `Nurse@2026` | Patients (add/edit), Appointments (add/edit), Medical Records (view only) |
| Patient | `fatmata` | `Patient@2026` | **View only**, and only their own profile, appointments and records |

Security measures:
- Passwords are stored only as **salted PBKDF2-SHA256 hashes**, never as plain text
- The same error message is shown for a wrong username, password or department
- **Lock-out**: 5 wrong attempts lock the account for 5 minutes
- A patient's data is filtered in the database query, so other patients' records are never loaded
- Permissions are enforced in the interface and again inside each button action

Add more accounts with `py -m database.create_user` (the account must belong to an existing
doctor, nurse or patient record).

## How the tasks are covered
| Task | Where |
|---|---|
| 1. GUI (PyQt6) | `gui/` - forms, tables and CRUD buttons linked to PostgreSQL |
| 2. Classes and objects | `models/` - 7 classes; instance, class (`total_created`, `from_row`) and static (`validate_phone`) methods; `demo.py` |
| 3. Data structures | `services/registry.py` - dictionary of objects; lists for search; tuples (`GENDERS`, `BLOOD_GROUPS`, `Patient.identity`) |
| 4. Encapsulation | Private `__attributes`, getters/setters and `@property` with validation in every model |
| 5. Inheritance | Single (`Patient -> Person`), hierarchical (`Person -> Patient/Doctor/Nurse`), multiple (`Doctor(Person, Auditable)`), overriding with `super()` |
| 6. Polymorphism and interfaces | Abstract `Entity`/`Person` with `get_role()`, `get_summary()`, `to_dict()`, `from_row()` implemented per subclass |
| 7. Database | `schema.sql`, `database/` - psycopg2, parameterised queries, repository pattern, constraints, foreign keys, `users` table for login |

## Digital Public Goods (DPG) alignment
| DPG indicator | How this project meets it |
|---|---|
| Relevance to SDGs | Supports **SDG 3 - Good Health and Well-being** by improving patient record keeping |
| Open licence | MIT licence (`LICENSE`) |
| Clear ownership | Authors listed in this repository; contributions tracked in Git history |
| Platform independence | Open-source stack only (Python, PostgreSQL, PyQt6); runs on Windows, Linux and macOS |
| Documentation | This README, code docstrings, SQL schema, demo and unit tests |
| Data extraction | CSV export on every table; standard SQL database |
| Privacy and applicable laws | Role-based access, hashed passwords, patients see only their own data; credentials in `.env` (never committed); only data needed for care is stored; sample data is fictional. Deploy with disk encryption, access control and backups for real patient data |
| Adherence to standards | ISO 8601 dates, SQL standard types, E.164-style phone numbers |
| Do no harm | Input validation, protected deletes, no double-booking, confirmation before delete |
| Interoperability | Clean repository layer so a REST/HL7-FHIR API can be added later |

## Running the tests
```bash
python -m unittest discover -s tests -t .
```

## Licence
MIT - see `LICENSE`.
