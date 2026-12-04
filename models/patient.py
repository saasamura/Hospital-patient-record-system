"""Patient: inherits from Person (single) and Auditable (multiple inheritance)."""
from .auditable import Auditable
from .person import Person


class Patient(Person, Auditable):
    TABLE = "patients"
    PK = "patient_id"
    BLOOD_GROUPS = ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-", "Unknown")

    def __init__(self, first_name, last_name, gender, date_of_birth, phone,
                 email="", blood_group="Unknown", address="",
                 emergency_contact="", person_id=None):
        super().__init__(first_name, last_name, gender, date_of_birth, phone, email, person_id)
        self.__blood_group = "Unknown"
        self.__address = ""
        self.__emergency_contact = ""
        self.blood_group = blood_group
        self.address = address
        self.emergency_contact = emergency_contact

    @property
    def blood_group(self):
        return self.__blood_group

    @blood_group.setter
    def blood_group(self, value):
        if value not in self.BLOOD_GROUPS:
            raise ValueError(f"Blood group must be one of: {', '.join(self.BLOOD_GROUPS)}.")
        self.__blood_group = value

    @property
    def address(self):
        return self.__address

    @address.setter
    def address(self, value):
        self.__address = (value or "").strip()

    @property
    def emergency_contact(self):
        return self.__emergency_contact

    @emergency_contact.setter
    def emergency_contact(self, value):
        value = (value or "").strip()
        if value and not self.validate_phone(value):
            raise ValueError("Emergency contact must be a valid phone number.")
        self.__emergency_contact = value

    @property
    def identity(self) -> tuple:
        """Immutable (id, name) pair - uses a tuple (extra credit, Task 3)."""
        return (self.id, self.full_name)

    def record_visit(self, reason: str) -> None:
        self.log_action(f"Visit: {reason}")

    # ---------- polymorphism: overridden methods ----------
    def get_role(self):
        return "Patient"

    def get_summary(self):
        return (f"{self.full_name}, {self.age} yrs, {self.gender} | "
                f"Blood group: {self.blood_group} | Phone: {self.phone}")

    def __str__(self):
        return f"{super().__str__()} (blood group {self.blood_group})"

    def to_dict(self):
        data = super().to_dict()
        data.update(blood_group=self.blood_group,
                    address=self.address or None,
                    emergency_contact=self.emergency_contact or None)
        return data

    @classmethod
    def from_row(cls, row):
        return cls(row["first_name"], row["last_name"], row["gender"],
                   row["date_of_birth"], row["phone"], row["email"] or "",
                   row["blood_group"], row["address"] or "",
                   row["emergency_contact"] or "", person_id=row["patient_id"])
