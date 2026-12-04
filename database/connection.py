"""PostgreSQL connection helper (Task 7) using psycopg2."""
import os
from contextlib import contextmanager
from pathlib import Path

import psycopg2
from psycopg2 import errors
from psycopg2.extras import RealDictCursor

ROOT = Path(__file__).resolve().parent.parent


def load_env(path=None):
    """Read KEY=VALUE pairs from .env so passwords never live in the source code."""
    path = Path(path) if path else ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


class Database:
    """Singleton: the whole application shares one set of connection settings."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            load_env()
            inst = super().__new__(cls)
            inst._config = {
                "host": os.getenv("DB_HOST", "localhost"),
                "port": int(os.getenv("DB_PORT", "5432")),
                "dbname": os.getenv("DB_NAME", "hospital_db"),
                "user": os.getenv("DB_USER", "postgres"),
                "password": os.getenv("DB_PASSWORD", ""),
            }
            cls._instance = inst
        return cls._instance

    @contextmanager
    def cursor(self):
        """Yield a dict cursor; commit on success, roll back on error."""
        conn = psycopg2.connect(cursor_factory=RealDictCursor, **self._config)
        try:
            with conn.cursor() as cur:
                yield cur
            conn.commit()
        except errors.UniqueViolation as exc:
            conn.rollback()
            raise ValueError("A record with the same unique value (phone, email, licence "
                             "number or doctor time slot) already exists.") from exc
        except errors.ForeignKeyViolation as exc:
            conn.rollback()
            raise ValueError("This record is linked to other records (or points to one that "
                             "no longer exists), so the change was refused.") from exc
        except errors.CheckViolation as exc:
            conn.rollback()
            raise ValueError("A value is outside the range allowed by the database.") from exc
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def test_connection(self):
        try:
            with self.cursor() as cur:
                cur.execute("SELECT 1")
            return True, "Connected"
        except Exception as exc:  # noqa: BLE001 - shown to the user
            return False, str(exc).strip()
