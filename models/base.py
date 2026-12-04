"""Base class shared by every object that is stored in the database."""
from abc import ABC, abstractmethod


class Entity(ABC):
    """Abstract parent of Person, Appointment and MedicalRecord.

    Encapsulation (Task 4): the id is stored in a private attribute and is only
    reachable through a validated property.
    """

    TABLE = ""   # database table name (set by subclasses)
    PK = ""      # primary-key column name (set by subclasses)

    def __init__(self, entity_id=None):
        self.__id = None
        self.id = entity_id
        super().__init__()

    @property
    def id(self):
        return self.__id

    @id.setter
    def id(self, value):
        if value is not None and (not isinstance(value, int) or value <= 0):
            raise ValueError("ID must be a positive whole number.")
        self.__id = value

    @abstractmethod
    def to_dict(self) -> dict:
        """Return the values to store, keyed by database column (without the id)."""

    @classmethod
    @abstractmethod
    def from_row(cls, row: dict):
        """Build an object from a database row (dictionary)."""
