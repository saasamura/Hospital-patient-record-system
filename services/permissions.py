"""Role-based access control: which role may do what on which screen.

C = create, R = read, U = update, D = delete
"""

PERMISSIONS = {
    "Admin":   {"Patients": "CRUD", "Doctors": "CRUD", "Nurses": "CRUD",
                "Appointments": "CRUD", "Medical Records": "CRUD"},
    "Doctor":  {"Patients": "CRU", "Appointments": "CRUD", "Medical Records": "CRU"},
    "Nurse":   {"Patients": "CRU", "Appointments": "CRU", "Medical Records": "R"},
    "Patient": {"Patients": "R", "Appointments": "R", "Medical Records": "R"},
}

TAB_ORDER = ("Patients", "Doctors", "Nurses", "Appointments", "Medical Records")


def allowed_actions(role: str, tab: str) -> str:
    return PERMISSIONS.get(role, {}).get(tab, "")


def visible_tabs(role: str) -> list:
    return [tab for tab in TAB_ORDER if tab in PERMISSIONS.get(role, {})]
