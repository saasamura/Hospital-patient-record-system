"""Doctor: single + multiple inheritance, overriding with super()."""
from .auditable import Auditable
from .person import Person


class Doctor(Person, Auditable):
    TABLE = "doctors"
    PK = "doctor_id"

    def __init__(self, first_name, last_name, gender, date_of_birth, phone,
                 email="", specialization="General Practice", license_no="",
                 consultation_fee=0.0, person_id=None):
        super().__init__(first_name, last_name, gender, date_of_birth, phone, email, person_id)
        self.__specialization = ""
        self.__license_no = ""
        self.__consultation_fee = 0.0
        self.specialization = specialization
        self.license_no = license_no
        self.consultation_fee = consultation_fee

    @property
    def specialization(self):
        return self.__specialization

    @specialization.setter
    def specialization(self, value):
        value = (value or "").strip()
        if not value:
            raise ValueError("Specialization is required.")
        self.__specialization = value

    @property
    def license_no(self):
        return self.__license_no

    @license_no.setter
    def license_no(self, value):
        value = (value or "").strip().upper()
        if not value:
            raise ValueError("Medical licence number is required.")
        self.__license_no = value

    @property
    def consultation_fee(self):
        return self.__consultation_fee

    @consultation_fee.setter
    def consultation_fee(self, value):
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError("Consultation fee must be a number.") from None
        if value < 0:
            raise ValueError("Consultation fee cannot be negative.")
        self.__consultation_fee = value

    def calculate_fee(self, visits: int = 1) -> float:
        """Instance method: total fee for a number of consultations."""
        return round(self.consultation_fee * visits, 2)

    def get_role(self):
        return "Doctor"

    def get_summary(self):
        return (f"Dr. {self.full_name} - {self.specialization} | "
                f"Licence: {self.license_no} | Fee: {self.consultation_fee:,.2f}")

    def __str__(self):
        return f"{super().__str__()} ({self.specialization})"

    def to_dict(self):
        data = super().to_dict()
        data.update(specialization=self.specialization,
                    license_no=self.license_no,
                    consultation_fee=self.consultation_fee)
        return data

    @classmethod
    def from_row(cls, row):
        return cls(row["first_name"], row["last_name"], row["gender"],
                   row["date_of_birth"], row["phone"], row["email"] or "",
                   row["specialization"], row["license_no"],
                   row["consultation_fee"], person_id=row["doctor_id"])
