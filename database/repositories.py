"""Repository classes: all SQL lives here, never in the GUI (Task 7)."""
from abc import ABC

from psycopg2 import sql

from database.connection import Database
from models import Appointment, Doctor, MedicalRecord, Nurse, Patient, User


class BaseRepository(ABC):
    """Generic CRUD. Subclasses only say which model/table they handle."""

    model_cls = None
    order_by = None   # column used for ORDER BY (defaults to the primary key)

    def __init__(self, db=None):
        self._db = db or Database()

    @property
    def _table(self):
        return sql.Identifier(self.model_cls.TABLE)

    @property
    def _pk(self):
        return sql.Identifier(self.model_cls.PK)

    def get_all(self):
        query = sql.SQL("SELECT * FROM {} ORDER BY {}").format(
            self._table, sql.Identifier(self.order_by or self.model_cls.PK))
        with self._db.cursor() as cur:
            cur.execute(query)
            return [self.model_cls.from_row(row) for row in cur.fetchall()]

    def get_by_id(self, entity_id):
        query = sql.SQL("SELECT * FROM {} WHERE {} = %s").format(self._table, self._pk)
        with self._db.cursor() as cur:
            cur.execute(query, (entity_id,))
            row = cur.fetchone()
            return self.model_cls.from_row(row) if row else None

    def get_where(self, column, value):
        """Rows where one column equals a value (column names come from our own code)."""
        query = sql.SQL("SELECT * FROM {} WHERE {} = %s ORDER BY {}").format(
            self._table, sql.Identifier(column),
            sql.Identifier(self.order_by or self.model_cls.PK))
        with self._db.cursor() as cur:
            cur.execute(query, (value,))
            return [self.model_cls.from_row(row) for row in cur.fetchall()]

    def count(self):
        with self._db.cursor() as cur:
            cur.execute(sql.SQL("SELECT COUNT(*) AS n FROM {}").format(self._table))
            return cur.fetchone()["n"]

    def add(self, model):
        data = model.to_dict()
        query = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING {}").format(
            self._table,
            sql.SQL(", ").join(sql.Identifier(c) for c in data),
            sql.SQL(", ").join(sql.Placeholder() for _ in data),
            self._pk)
        with self._db.cursor() as cur:
            cur.execute(query, list(data.values()))
            model.id = cur.fetchone()[self.model_cls.PK]
        return model

    def update(self, model):
        if model.id is None:
            raise ValueError("Select a saved record before updating.")
        data = model.to_dict()
        query = sql.SQL("UPDATE {} SET {} WHERE {} = %s").format(
            self._table,
            sql.SQL(", ").join(sql.SQL("{} = %s").format(sql.Identifier(c)) for c in data),
            self._pk)
        with self._db.cursor() as cur:
            cur.execute(query, list(data.values()) + [model.id])
            if cur.rowcount == 0:
                raise ValueError("That record no longer exists.")
        return model

    def delete(self, entity_id):
        query = sql.SQL("DELETE FROM {} WHERE {} = %s").format(self._table, self._pk)
        with self._db.cursor() as cur:
            cur.execute(query, (entity_id,))
            if cur.rowcount == 0:
                raise ValueError("That record no longer exists.")


class PatientRepository(BaseRepository):
    model_cls = Patient


class DoctorRepository(BaseRepository):
    model_cls = Doctor


class NurseRepository(BaseRepository):
    model_cls = Nurse


class AppointmentRepository(BaseRepository):
    model_cls = Appointment
    order_by = "appointment_datetime"


class MedicalRecordRepository(BaseRepository):
    model_cls = MedicalRecord
    order_by = "record_date"


class UserRepository(BaseRepository):
    model_cls = User

    def get_by_username(self, username):
        rows = self.get_where("username", (username or "").strip().lower())
        return rows[0] if rows else None

    def save_security_state(self, user):
        """Store the failed-attempt counter and lock time after a login try."""
        with self._db.cursor() as cur:
            cur.execute("UPDATE users SET failed_attempts = %s, locked_until = %s "
                        "WHERE user_id = %s", (user.failed_attempts, user.locked_until, user.id))
