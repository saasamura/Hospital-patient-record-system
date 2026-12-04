"""MedicalRecord: a diagnosis and treatment entered by a doctor for a patient."""
from datetime import date

from .base import Entity


class MedicalRecord(Entity):
    TABLE = "medical_records"
    PK = "record_id"

    def __init__(self, patient_id, doctor_id, diagnosis, treatment="",
                 notes="", record_date=None, record_id=None):
        super().__init__(record_id)
        self.__patient_id = None
        self.__doctor_id = None
        self.__diagnosis = ""
        self.__treatment = ""
        self.__notes = ""
        self.__record_date = date.today()
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.diagnosis = diagnosis
        self.treatment = treatment
        self.notes = notes
        if record_date is not None:
            self.record_date = record_date

    @property
    def patient_id(self):
        return self.__patient_id

    @patient_id.setter
    def patient_id(self, value):
        if not isinstance(value, int) or value <= 0:
            raise ValueError("Patient must be selected.")
        self.__patient_id = value

    @property
    def doctor_id(self):
        return self.__doctor_id

    @doctor_id.setter
    def doctor_id(self, value):
        if not isinstance(value, int) or value <= 0:
            raise ValueError("Doctor must be selected.")
        self.__doctor_id = value

    @property
    def diagnosis(self):
        return self.__diagnosis

    @diagnosis.setter
    def diagnosis(self, value):
        value = (value or "").strip()
        if not value:
            raise ValueError("Diagnosis is required.")
        self.__diagnosis = value

    @property
    def treatment(self):
        return self.__treatment

    @treatment.setter
    def treatment(self, value):
        self.__treatment = (value or "").strip()

    @property
    def notes(self):
        return self.__notes

    @notes.setter
    def notes(self, value):
        self.__notes = (value or "").strip()

    @property
    def record_date(self):
        return self.__record_date

    @record_date.setter
    def record_date(self, value):
        if isinstance(value, str):
            try:
                value = date.fromisoformat(value)
            except ValueError:
                raise ValueError("Record date must be in YYYY-MM-DD format.") from None
        if value > date.today():
            raise ValueError("Record date cannot be in the future.")
        self.__record_date = value

    def to_dict(self):
        return {"patient_id": self.patient_id, "doctor_id": self.doctor_id,
                "record_date": self.record_date, "diagnosis": self.diagnosis,
                "treatment": self.treatment or None, "notes": self.notes or None}

    @classmethod
    def from_row(cls, row):
        return cls(row["patient_id"], row["doctor_id"], row["diagnosis"],
                   row["treatment"] or "", row["notes"] or "",
                   row["record_date"], record_id=row["record_id"])

    def __str__(self):
        return f"Record #{self.id or 'new'}: patient {self.patient_id} - {self.diagnosis} ({self.record_date})"
