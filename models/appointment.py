"""Appointment: links a patient and a doctor at a given time."""
from datetime import datetime

from .base import Entity


class Appointment(Entity):
    TABLE = "appointments"
    PK = "appointment_id"
    STATUSES = ("Scheduled", "Completed", "Cancelled")

    def __init__(self, patient_id, doctor_id, appointment_datetime,
                 reason, status="Scheduled", appointment_id=None):
        super().__init__(appointment_id)
        self.__patient_id = None
        self.__doctor_id = None
        self.__appointment_datetime = None
        self.__reason = ""
        self.__status = "Scheduled"
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.appointment_datetime = appointment_datetime
        self.reason = reason
        self.status = status

    @staticmethod
    def parse_datetime(value) -> datetime:
        if isinstance(value, datetime):
            return value.replace(second=0, microsecond=0)
        for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S"):
            try:
                return datetime.strptime(str(value), fmt)
            except ValueError:
                continue
        raise ValueError("Appointment time must look like 2026-12-01 09:30.")

    @staticmethod
    def _check_ref(value, label):
        if not isinstance(value, int) or value <= 0:
            raise ValueError(f"{label} must be selected.")
        return value

    @property
    def patient_id(self):
        return self.__patient_id

    @patient_id.setter
    def patient_id(self, value):
        self.__patient_id = self._check_ref(value, "Patient")

    @property
    def doctor_id(self):
        return self.__doctor_id

    @doctor_id.setter
    def doctor_id(self, value):
        self.__doctor_id = self._check_ref(value, "Doctor")

    @property
    def appointment_datetime(self):
        return self.__appointment_datetime

    @appointment_datetime.setter
    def appointment_datetime(self, value):
        self.__appointment_datetime = self.parse_datetime(value)

    @property
    def reason(self):
        return self.__reason

    @reason.setter
    def reason(self, value):
        value = (value or "").strip()
        if not value:
            raise ValueError("Reason for the visit is required.")
        self.__reason = value

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, value):
        if value not in self.STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(self.STATUSES)}.")
        self.__status = value

    @property
    def is_upcoming(self) -> bool:
        return self.status == "Scheduled" and self.appointment_datetime > datetime.now()

    # ---------- behaviour ----------
    def complete(self):
        if self.status == "Cancelled":
            raise ValueError("A cancelled appointment cannot be completed.")
        self.status = "Completed"

    def cancel(self):
        if self.status == "Completed":
            raise ValueError("A completed appointment cannot be cancelled.")
        self.status = "Cancelled"

    def reschedule(self, new_datetime):
        if self.status != "Scheduled":
            raise ValueError("Only scheduled appointments can be rescheduled.")
        self.appointment_datetime = new_datetime

    def to_dict(self):
        return {"patient_id": self.patient_id, "doctor_id": self.doctor_id,
                "appointment_datetime": self.appointment_datetime,
                "reason": self.reason, "status": self.status}

    @classmethod
    def from_row(cls, row):
        return cls(row["patient_id"], row["doctor_id"], row["appointment_datetime"],
                   row["reason"], row["status"], appointment_id=row["appointment_id"])

    def __str__(self):
        return (f"Appointment #{self.id or 'new'}: patient {self.patient_id} with doctor "
                f"{self.doctor_id} on {self.appointment_datetime:%Y-%m-%d %H:%M} [{self.status}]")
