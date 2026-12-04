"""Create a login account.   Usage:  py -m database.create_user

The account must belong to an existing record. Look up its ID in the app
(first column of the Doctors / Nurses / Patients table).
"""
from getpass import getpass

from database.repositories import UserRepository
from models import User

LINK_FIELD = {"Doctor": "doctor_id", "Nurse": "nurse_id", "Patient": "patient_id"}


def main():
    username = input("Username: ").strip()
    role = input(f"Department {User.ROLES}: ").strip().title()
    link = {}
    if role in LINK_FIELD:
        link[LINK_FIELD[role]] = int(input(f"ID of the {role.lower()} record: "))
    password = getpass("Password (hidden): ")
    if password != getpass("Repeat password: "):
        print("Passwords do not match.")
        return
    try:
        UserRepository().add(User.create(username, password, role, **link))
        print(f"Account '{username.lower()}' created.")
    except ValueError as exc:
        print("Could not create the account:", exc)


if __name__ == "__main__":
    main()
