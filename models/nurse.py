"""Nurse: hierarchical inheritance (Person -> Patient / Doctor / Nurse)."""
from .person import Person


class Nurse(Person):
    TABLE = "nurses"
    PK = "nurse_id"
    SHIFTS = ("Morning", "Afternoon", "Night")

    def __init__(self, first_name, last_name, gender, date_of_birth, phone,
                 email="", ward="General", shift="Morning", person_id=None):
        super().__init__(first_name, last_name, gender, date_of_birth, phone, email, person_id)
        self.__ward = ""
        self.__shift = ""
        self.ward = ward
        self.shift = shift

    @property
    def ward(self):
        return self.__ward

    @ward.setter
    def ward(self, value):
        value = (value or "").strip()
        if not value:
            raise ValueError("Ward is required.")
        self.__ward = value

    @property
    def shift(self):
        return self.__shift

    @shift.setter
    def shift(self, value):
        if value not in self.SHIFTS:
            raise ValueError(f"Shift must be one of: {', '.join(self.SHIFTS)}.")
        self.__shift = value

    def get_role(self):
        return "Nurse"

    def get_summary(self):
        return f"Nurse {self.full_name} | Ward: {self.ward} | Shift: {self.shift}"

    def to_dict(self):
        data = super().to_dict()
        data.update(ward=self.ward, shift=self.shift)
        return data

    @classmethod
    def from_row(cls, row):
        return cls(row["first_name"], row["last_name"], row["gender"],
                   row["date_of_birth"], row["phone"], row["email"] or "",
                   row["ward"], row["shift"], person_id=row["nurse_id"])
