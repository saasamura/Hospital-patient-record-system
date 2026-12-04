"""Mixin used to demonstrate multiple inheritance (Task 5)."""
from datetime import datetime


class Auditable:
    """Adds a small in-memory audit trail to any class that inherits it."""

    def log_action(self, action: str) -> None:
        if not hasattr(self, "_audit_log"):
            self._audit_log = []
        self._audit_log.append((datetime.now().isoformat(timespec="seconds"), action))

    @property
    def audit_log(self) -> tuple:
        # A tuple is returned so callers cannot modify the history.
        return tuple(getattr(self, "_audit_log", ()))
