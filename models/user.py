"""User account used by the login system (encapsulation: the hash is never exposed as text)."""
import re
from datetime import datetime, timedelta

from services.security import hash_password, validate_password_strength, verify_password
from .base import Entity


class User(Entity):
    TABLE = "users"
    PK = "user_id"
    ROLES = ("Admin", "Doctor", "Nurse", "Patient")
    _USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9._-]{3,50}$")

    def __init__(self, username, role, password_hash, salt, doctor_id=None, nurse_id=None,
                 patient_id=None, failed_attempts=0, locked_until=None, user_id=None):
        super().__init__(user_id)
        self.__username = ""
        self.__role = ""
        self.__password_hash = password_hash
        self.__salt = salt
        self.__doctor_id = doctor_id
        self.__nurse_id = nurse_id
        self.__patient_id = patient_id
        self.__failed_attempts = failed_attempts or 0
        self.__locked_until = locked_until
        self.username = username
        self.role = role
        self._check_link()

    @classmethod
    def create(cls, username, password, role, doctor_id=None, nurse_id=None, patient_id=None):
        """Factory: validates the password, then stores only its salted hash."""
        validate_password_strength(password)
        password_hash, salt = hash_password(password)
        return cls(username, role, password_hash, salt, doctor_id, nurse_id, patient_id)

    # ---------- properties ----------
    @property
    def username(self):
        return self.__username

    @username.setter
    def username(self, value):
        value = (value or "").strip()
        if not self._USERNAME_PATTERN.match(value):
            raise ValueError("Username must be 3-50 characters: letters, digits, . _ -")
        self.__username = value.lower()

    @property
    def role(self):
        return self.__role

    @role.setter
    def role(self, value):
        if value not in self.ROLES:
            raise ValueError(f"Role must be one of: {', '.join(self.ROLES)}.")
        self.__role = value

    @property
    def linked_id(self):
        """Id of the doctor / nurse / patient record this account belongs to."""
        return {"Doctor": self.__doctor_id, "Nurse": self.__nurse_id,
                "Patient": self.__patient_id}.get(self.__role)

    @property
    def failed_attempts(self):
        return self.__failed_attempts

    @property
    def locked_until(self):
        return self.__locked_until

    @property
    def is_locked(self) -> bool:
        return bool(self.__locked_until and self.__locked_until > datetime.now())

    def _check_link(self):
        if self.__role != "Admin" and self.linked_id is None:
            raise ValueError(f"A {self.__role} account must be linked to a "
                             f"{self.__role.lower()} record.")

    # ---------- behaviour ----------
    def verify_password(self, password: str) -> bool:
        return verify_password(password, self.__password_hash, self.__salt)

    def change_password(self, new_password: str) -> None:
        validate_password_strength(new_password)
        self.__password_hash, self.__salt = hash_password(new_password)

    def register_failed_attempt(self, max_attempts=5, lock_minutes=5) -> None:
        self.__failed_attempts += 1
        if self.__failed_attempts >= max_attempts:
            self.__locked_until = datetime.now() + timedelta(minutes=lock_minutes)

    def reset_attempts(self) -> None:
        self.__failed_attempts = 0
        self.__locked_until = None

    def clear_lock_if_expired(self) -> bool:
        if self.__locked_until and self.__locked_until <= datetime.now():
            self.reset_attempts()
            return True
        return False

    def to_dict(self):
        return {"username": self.username, "password_hash": self.__password_hash,
                "salt": self.__salt, "role": self.role, "doctor_id": self.__doctor_id,
                "nurse_id": self.__nurse_id, "patient_id": self.__patient_id,
                "failed_attempts": self.__failed_attempts, "locked_until": self.__locked_until}

    @classmethod
    def from_row(cls, row):
        return cls(row["username"], row["role"], row["password_hash"], row["salt"],
                   row["doctor_id"], row["nurse_id"], row["patient_id"],
                   row["failed_attempts"], row["locked_until"], user_id=row["user_id"])

    def __str__(self):
        return f"User #{self.id or 'new'}: {self.username} ({self.role})"   # never shows the hash
