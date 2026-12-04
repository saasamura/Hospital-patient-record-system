"""Main window: one tab per entity (Task 1)."""
from datetime import date

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QLabel, QMainWindow, QMessageBox, QTabWidget

from database.connection import Database
from database.repositories import (AppointmentRepository, DoctorRepository,
                                   MedicalRecordRepository, NurseRepository,
                                   PatientRepository)
from gui.entity_tab import EntityTab, FieldSpec
from models import Appointment, Doctor, MedicalRecord, Nurse, Patient, Person


# ----------------------------------------------------- model factories
def build_patient(v, pid):
    return Patient(v["first_name"], v["last_name"], v["gender"], v["date_of_birth"],
                   v["phone"], v["email"], v["blood_group"], v["address"],
                   v["emergency_contact"], person_id=pid)


def build_doctor(v, pid):
    return Doctor(v["first_name"], v["last_name"], v["gender"], v["date_of_birth"],
                  v["phone"], v["email"], v["specialization"], v["license_no"],
                  v["consultation_fee"], person_id=pid)


def build_nurse(v, pid):
    return Nurse(v["first_name"], v["last_name"], v["gender"], v["date_of_birth"],
                 v["phone"], v["email"], v["ward"], v["shift"], person_id=pid)


def build_appointment(v, pid):
    return Appointment(v["patient_id"], v["doctor_id"], v["appointment_datetime"],
                       v["reason"], v["status"], appointment_id=pid)


def build_record(v, pid):
    return MedicalRecord(v["patient_id"], v["doctor_id"], v["diagnosis"], v["treatment"],
                         v["notes"], v["record_date"], record_id=pid)


def person_fields():
    return [
        FieldSpec("first_name", "First name"),
        FieldSpec("last_name", "Last name"),
        FieldSpec("gender", "Gender", "combo", Person.GENDERS),
        FieldSpec("date_of_birth", "Date of birth", "date", default=date(2000, 1, 1)),
        FieldSpec("phone", "Phone", tooltip="e.g. +23276123456"),
        FieldSpec("email", "Email", required=False),
    ]


class MainWindow(QMainWindow):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.logged_out = False
        self.setWindowTitle(f"Hospital Patient Record System - {session.username} ({session.role})")
        self.resize(1280, 740)

        self.db = Database()
        self.patients = PatientRepository(self.db)
        self.doctors = DoctorRepository(self.db)
        self.nurses = NurseRepository(self.db)
        self.appointments = AppointmentRepository(self.db)
        self.records = MedicalRecordRepository(self.db)

        toolbar = self.addToolBar("Account")
        toolbar.setMovable(False)
        toolbar.addWidget(QLabel(f"  Signed in as  {session.username}  |  {session.role}  "))
        logout = QAction("Log out", self)
        logout.triggered.connect(self._logout)
        toolbar.addAction(logout)

        # Each role only gets the tabs that its permissions allow.
        builders = {"Patients": self._patients_tab, "Doctors": self._doctors_tab,
                    "Nurses": self._nurses_tab, "Appointments": self._appointments_tab,
                    "Medical Records": self._records_tab}
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self._entity_tabs = []
        for name in session.tabs():
            tab = builders[name]()
            self._entity_tabs.append(tab)
            self.tabs.addTab(tab, "My Profile" if (name == "Patients" and self._is_patient) else name)
        self.tabs.currentChanged.connect(self._on_tab_changed)
        self.statusBar().showMessage("Hospital Patient Record System - open-source, MIT licence")
        self._check_database()

    @property
    def _is_patient(self):
        return self.session.role == "Patient"

    def _scope(self, repo, column=None):
        """Patients load only their own rows from the database (privacy)."""
        if not self._is_patient:
            return None
        pid = self.session.linked_id
        if column is None:
            return lambda: [m for m in [repo.get_by_id(pid)] if m]
        return lambda: repo.get_where(column, pid)

    # ------------------------------------------------------------ tabs
    def _patients_tab(self):
        fields = person_fields() + [
            FieldSpec("blood_group", "Blood group", "combo", Patient.BLOOD_GROUPS),
            FieldSpec("address", "Address", "multiline", required=False),
            FieldSpec("emergency_contact", "Emergency contact", required=False),
        ]
        columns = [("ID", "id"), ("Name", "full_name"), ("Gender", "gender"), ("Age", "age"),
                   ("Phone", "phone"), ("Blood group", "blood_group")]
        return EntityTab("Patients", self.patients, fields, columns, build_patient,
                         self.session.actions("Patients"), self._scope(self.patients))

    def _doctors_tab(self):
        fields = person_fields() + [
            FieldSpec("specialization", "Specialization"),
            FieldSpec("license_no", "Licence no."),
            FieldSpec("consultation_fee", "Consultation fee", "money"),
        ]
        columns = [("ID", "id"), ("Name", "full_name"), ("Specialization", "specialization"),
                   ("Licence", "license_no"), ("Fee", lambda m, r: f"{m.consultation_fee:,.2f}"),
                   ("Phone", "phone")]
        return EntityTab("Doctors", self.doctors, fields, columns, build_doctor,
                         self.session.actions("Doctors"))

    def _nurses_tab(self):
        fields = person_fields() + [
            FieldSpec("ward", "Ward"),
            FieldSpec("shift", "Shift", "combo", Nurse.SHIFTS),
        ]
        columns = [("ID", "id"), ("Name", "full_name"), ("Ward", "ward"),
                   ("Shift", "shift"), ("Phone", "phone")]
        return EntityTab("Nurses", self.nurses, fields, columns, build_nurse,
                         self.session.actions("Nurses"))

    def _patient_choices(self):
        if self._is_patient:                      # a patient never sees other patients' names
            own = self.patients.get_by_id(self.session.linked_id)
            return [(own.id, f"{own.id} - {own.full_name}")] if own else []
        return [(p.id, f"{p.id} - {p.full_name}") for p in self.patients.get_all()]

    def _doctor_choices(self):
        return [(d.id, f"{d.id} - Dr. {d.full_name} ({d.specialization})")
                for d in self.doctors.get_all()]

    def _appointments_tab(self):
        fields = [
            FieldSpec("patient_id", "Patient", "ref", self._patient_choices),
            FieldSpec("doctor_id", "Doctor", "ref", self._doctor_choices),
            FieldSpec("appointment_datetime", "Date and time", "datetime"),
            FieldSpec("reason", "Reason"),
            FieldSpec("status", "Status", "combo", Appointment.STATUSES),
        ]
        columns = [
            ("ID", "id"),
            ("Patient", lambda m, ref: ref("patient_id", m.patient_id)),
            ("Doctor", lambda m, ref: ref("doctor_id", m.doctor_id)),
            ("When", lambda m, ref: f"{m.appointment_datetime:%Y-%m-%d %H:%M}"),
            ("Reason", "reason"), ("Status", "status"),
        ]
        return EntityTab("Appointments", self.appointments, fields, columns, build_appointment,
                         self.session.actions("Appointments"),
                         self._scope(self.appointments, "patient_id"))

    def _records_tab(self):
        fields = [
            FieldSpec("patient_id", "Patient", "ref", self._patient_choices),
            FieldSpec("doctor_id", "Doctor", "ref", self._doctor_choices),
            FieldSpec("record_date", "Record date", "date"),
            FieldSpec("diagnosis", "Diagnosis"),
            FieldSpec("treatment", "Treatment", "multiline", required=False),
            FieldSpec("notes", "Notes", "multiline", required=False),
        ]
        columns = [
            ("ID", "id"),
            ("Patient", lambda m, ref: ref("patient_id", m.patient_id)),
            ("Doctor", lambda m, ref: ref("doctor_id", m.doctor_id)),
            ("Date", "record_date"), ("Diagnosis", "diagnosis"),
        ]
        return EntityTab("Medical Records", self.records, fields, columns, build_record,
                         self.session.actions("Medical Records"),
                         self._scope(self.records, "patient_id"))

    # -------------------------------------------------------- behaviour
    def _on_tab_changed(self, index):
        self._entity_tabs[index].refresh()   # always show fresh data and choices

    def _logout(self):
        self.logged_out = True
        self.close()

    def _check_database(self):
        ok, message = self.db.test_connection()
        if not ok:
            QMessageBox.critical(
                self, "Cannot connect to PostgreSQL",
                f"{message}\n\nSteps:\n1. Start PostgreSQL.\n2. Copy .env.example to .env "
                "and fill in your settings.\n3. Run: python -m database.init_db")
            return
        if self._entity_tabs:
            self._entity_tabs[0].refresh()
