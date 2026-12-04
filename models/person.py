"""Abstract Person class: encapsulation, inheritance and polymorphism (Tasks 2, 4, 5, 6)."""
import re
from abc import abstractmethod
from datetime import date, datetime

from .base import Entity


class Person(Entity):
    """Abstract base class for Patient, Doctor and Nurse."""

    GENDERS = ("Male", "Female", "Other")                      # tuple = immutable
    _PHONE_PATTERN = re.compile(r"^\+?[0-9][0-9\s\-]{6,18}$")
    _EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    _total_created = 0                                          # class attribute

    def __init__(self, first_name, last_name, gender, date_of_birth,
                 phone, email="", person_id=None):
        super().__init__(person_id)
        # Private variables (Task 4)
        self.__first_name = ""
        self.__last_name = ""
        self.__gender = ""
        self.__date_of_birth = None
        self.__phone = ""
        self.__email = ""
        # Assigning through the properties runs the validation
        self.first_name = first_name
        self.last_name = last_name
        self.gender = gender
        self.date_of_birth = date_of_birth
        self.phone = phone
        self.email = email
        Person._total_created += 1

    # ---------- static / class methods (Task 2) ----------
    @staticmethod
    def validate_phone(phone: str) -> bool:
        return bool(Person._PHONE_PATTERN.match((phone or "").strip()))

    @staticmethod
    def _clean_name(value, label):
        value = (value or "").strip()
        stripped = value.replace(" ", "").replace("-", "").replace("'", "").replace(".", "")
        if not value or not stripped.isalpha() or len(value) > 50:
            raise ValueError(f"{label} must contain letters only (max 50 characters).")
        return value

    @staticmethod
    def _to_date(value):
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        try:
            return date.fromisoformat(str(value))
        except ValueError:
            raise ValueError("Date of birth must be in YYYY-MM-DD format.") from None

    @classmethod
    def total_created(cls) -> int:
        return Person._total_created

    # ---------- getters / setters with validation ----------
    @property
    def first_name(self):
        return self.__first_name

    @first_name.setter
    def first_name(self, value):
        self.__first_name = self._clean_name(value, "First name")

    @property
    def last_name(self):
        return self.__last_name

    @last_name.setter
    def last_name(self, value):
        self.__last_name = self._clean_name(value, "Last name")

    @property
    def gender(self):
        return self.__gender

    @gender.setter
    def gender(self, value):
        if value not in self.GENDERS:
            raise ValueError(f"Gender must be one of: {', '.join(self.GENDERS)}.")
        self.__gender = value

    @property
    def date_of_birth(self):
        return self.__date_of_birth

    @date_of_birth.setter
    def date_of_birth(self, value):
        dob = self._to_date(value)
        if dob > date.today() or dob.year < 1900:
            raise ValueError("Date of birth must be between 1900 and today.")
        self.__date_of_birth = dob

    @property
    def phone(self):
        return self.__phone

    @phone.setter
    def phone(self, value):
        if not self.validate_phone(value):
            raise ValueError("Phone must be 7-15 digits, e.g. +23276123456.")
        self.__phone = value.strip()

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, value):
        value = (value or "").strip()
        if value and not self._EMAIL_PATTERN.match(value):
            raise ValueError("Email address is not valid.")
        self.__email = value

    # ---------- read-only computed properties ----------
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self) -> int:
        today = date.today()
        dob = self.date_of_birth
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    # ---------- abstract methods (Task 6) ----------
    @abstractmethod
    def get_role(self) -> str:
        """Return the role name, e.g. 'Doctor'."""

    @abstractmethod
    def get_summary(self) -> str:
        """Return a one-line description. Every subclass implements it differently."""

    # ---------- shared behaviour ----------
    def display_card(self) -> str:
        """Template method: uses the polymorphic methods of the subclass."""
        line = "-" * 60
        return f"{line}\n[{self.get_role().upper()}]\n{self.get_summary()}\n{line}"

    def to_dict(self) -> dict:
        return {
            "first_name": self.first_name,
            "last_name": self.last_name,
            "gender": self.gender,
            "date_of_birth": self.date_of_birth,
            "phone": self.phone,
            "email": self.email or None,
        }

    def __str__(self):
        return f"{self.get_role()} #{self.id if self.id else 'new'}: {self.full_name}"

    def __repr__(self):
        return f"<{type(self).__name__} id={self.id} name={self.full_name!r}>"
