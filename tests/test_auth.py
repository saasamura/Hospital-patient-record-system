import unittest
from datetime import datetime, timedelta

from models import User
from services.auth import MAX_ATTEMPTS, AuthService
from services.permissions import allowed_actions, visible_tabs
from services.security import hash_password, validate_password_strength, verify_password


class FakeUsers:
    """Stands in for the database so the login rules can be tested offline."""

    def __init__(self, *users):
        self.users = {u.username: u for u in users}
        self.saves = 0

    def get_by_username(self, name):
        return self.users.get(name.strip().lower())

    def save_security_state(self, user):
        self.saves += 1


def make_service():
    users = [
        User.create("admin", "Admin@2026", "Admin"),
        User.create("dr.jalloh", "Doctor@2026", "Doctor", doctor_id=1),
        User.create("nurse.bah", "Nurse@2026", "Nurse", nurse_id=1),
        User.create("fatmata", "Patient@2026", "Patient", patient_id=7),
    ]
    return AuthService(FakeUsers(*users))


class TestSecurity(unittest.TestCase):
    def test_hash_is_salted_and_verifiable(self):
        h1, s1 = hash_password("Secret123")
        h2, s2 = hash_password("Secret123")
        self.assertNotEqual(h1, h2)                 # different salts -> different hashes
        self.assertNotIn("Secret123", h1)
        self.assertTrue(verify_password("Secret123", h1, s1))
        self.assertFalse(verify_password("secret123", h1, s1))

    def test_password_strength(self):
        for bad in ("short1", "alllettersnodigit", "12345678", ""):
            with self.assertRaises(ValueError):
                validate_password_strength(bad)
        validate_password_strength("Good1234")


class TestUserModel(unittest.TestCase):
    def test_username_lowercased_and_validated(self):
        self.assertEqual(User.create("DrSmith", "Doctor@2026", "Doctor", doctor_id=1).username, "drsmith")
        with self.assertRaises(ValueError):
            User.create("a b", "Doctor@2026", "Doctor", doctor_id=1)

    def test_role_must_be_linked(self):
        with self.assertRaises(ValueError):
            User.create("nobody", "Nurse@2026", "Nurse")          # no nurse_id
        with self.assertRaises(ValueError):
            User.create("boss", "Admin@2026", "Manager")

    def test_hash_not_in_string_output(self):
        u = User.create("admin", "Admin@2026", "Admin")
        self.assertNotIn(u.to_dict()["password_hash"], str(u))

    def test_row_round_trip(self):
        u = User.create("fatmata", "Patient@2026", "Patient", patient_id=3)
        clone = User.from_row(dict(u.to_dict(), user_id=9))
        self.assertTrue(clone.verify_password("Patient@2026"))
        self.assertEqual((clone.id, clone.linked_id), (9, 3))


class TestPermissions(unittest.TestCase):
    def test_roles_have_different_access(self):
        self.assertEqual(visible_tabs("Patient"), ["Patients", "Appointments", "Medical Records"])
        self.assertIn("Doctors", visible_tabs("Admin"))
        self.assertNotIn("Doctors", visible_tabs("Nurse"))
        self.assertEqual(allowed_actions("Nurse", "Medical Records"), "R")
        self.assertNotIn("D", allowed_actions("Doctor", "Patients"))
        self.assertEqual(allowed_actions("Patient", "Doctors"), "")


class TestLogin(unittest.TestCase):
    def setUp(self):
        self.auth = make_service()

    def test_each_role_has_its_own_password(self):
        s = self.auth.login("dr.jalloh", "Doctor@2026", "Doctor")
        self.assertEqual((s.role, s.linked_id), ("Doctor", 1))
        self.assertEqual(self.auth.login("fatmata", "Patient@2026", "Patient").linked_id, 7)
        with self.assertRaises(ValueError):                      # another role's password
            self.auth.login("dr.jalloh", "Nurse@2026", "Doctor")

    def test_wrong_department_rejected(self):
        with self.assertRaises(ValueError):
            self.auth.login("dr.jalloh", "Doctor@2026", "Nurse")

    def test_username_case_insensitive_and_unknown_user(self):
        self.assertEqual(self.auth.login("ADMIN", "Admin@2026", "Admin").role, "Admin")
        with self.assertRaises(ValueError) as ctx:
            self.auth.login("ghost", "Whatever1", "Admin")
        self.assertIn("Invalid", str(ctx.exception))

    def test_lockout_after_repeated_failures(self):
        for _ in range(MAX_ATTEMPTS):
            with self.assertRaises(ValueError):
                self.auth.login("nurse.bah", "wrong-pass1", "Nurse")
        with self.assertRaises(ValueError) as ctx:
            self.auth.login("nurse.bah", "Nurse@2026", "Nurse")   # right password, still locked
        self.assertIn("locked", str(ctx.exception))

    def test_lock_expires(self):
        user = self.auth._repo.users["nurse.bah"]
        for _ in range(MAX_ATTEMPTS):
            user.register_failed_attempt(MAX_ATTEMPTS, 5)
        user._User__locked_until = datetime.now() - timedelta(seconds=1)
        self.assertEqual(self.auth.login("nurse.bah", "Nurse@2026", "Nurse").role, "Nurse")
        self.assertEqual(user.failed_attempts, 0)

    def test_empty_fields(self):
        with self.assertRaises(ValueError):
            self.auth.login("", "", "Admin")


if __name__ == "__main__":
    unittest.main()
