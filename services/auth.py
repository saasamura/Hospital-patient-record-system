"""Login logic: checks the password, applies the lock-out rule, returns a Session."""
from services.permissions import allowed_actions, visible_tabs
from services.security import hash_password

MAX_ATTEMPTS = 5
LOCK_MINUTES = 5
INVALID = "Invalid username, password or department."


class Session:
    """Describes who is logged in and what they may do."""

    def __init__(self, user):
        self.user_id = user.id
        self.username = user.username
        self.role = user.role
        self.linked_id = user.linked_id    # their own doctor / nurse / patient record

    def actions(self, tab: str) -> str:
        return allowed_actions(self.role, tab)

    def tabs(self) -> list:
        return visible_tabs(self.role)

    def __str__(self):
        return f"{self.username} ({self.role})"


class AuthService:
    def __init__(self, repository=None):
        if repository is None:
            from database.repositories import UserRepository   # imported late: needs psycopg2
            repository = UserRepository()
        self._repo = repository

    def login(self, username: str, password: str, role: str) -> Session:
        username = (username or "").strip()
        if not username or not password:
            raise ValueError("Enter your username and password.")

        user = self._repo.get_by_username(username)
        if user is None:
            hash_password(password)          # same work as a real check, so timing reveals nothing
            raise ValueError(INVALID)

        if user.clear_lock_if_expired():
            self._repo.save_security_state(user)
        if user.is_locked:
            raise ValueError(f"Too many failed attempts. Account locked until "
                             f"{user.locked_until:%H:%M}. Try again then.")

        if user.role != role or not user.verify_password(password):
            user.register_failed_attempt(MAX_ATTEMPTS, LOCK_MINUTES)
            self._repo.save_security_state(user)
            raise ValueError(INVALID)

        if user.failed_attempts:
            user.reset_attempts()
            self._repo.save_security_state(user)
        return Session(user)
