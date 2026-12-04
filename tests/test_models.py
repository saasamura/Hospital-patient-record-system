import unittest
from datetime import date, datetime, timedelta

from models import Appointment, Doctor, MedicalRecord, Nurse, Patient, Person
from services.registry import Registry


def make_patient(**kw):
    args = dict(first_name="Fatmata", last_name="Kamara", gender="Female",
                date_of_birth=date(1994, 3, 12), phone="+23276000001")
    args.update(kw)
    return Patient(**args)


class TestEncapsulation(unittest.TestCase):
    def test_private_attribute_not_directly_accessible(self):
        with self.assertRaises(AttributeError):
            make_patient().__phone

    def test_setter_validation(self):
        p = make_patient()
        for field, bad in [("phone", "12"), ("gender", "x"), ("blood_group", "Z+"),
                           ("first_name", "R2D2"), ("email", "nope")]:
            with self.assertRaises(ValueError):
                setattr(p, field, bad)

    def test_future_birth_date_rejected(self):
        with self.assertRaises(ValueError):
            make_patient(date_of_birth=date.today() + timedelta(days=1))

    def test_age(self):
        today = date.today()
        p = make_patient(date_of_birth=date(today.year - 30, today.month, 1))
        self.assertEqual(p.age, 30)


class TestInheritanceAndPolymorphism(unittest.TestCase):
    def test_abstract_person(self):
        with self.assertRaises(TypeError):
            Person("A", "B", "Male", date(2000, 1, 1), "+23270000000")

    def test_polymorphic_summary(self):
        d = Doctor("Sorie", "Jalloh", "Male", date(1978, 5, 9), "+23288000101",
                   specialization="Cardiology", license_no="x1", consultation_fee=100)
        n = Nurse("Isatu", "Bah", "Female", date(1991, 2, 14), "+23299000201")
        summaries = {type(o).__name__: o.get_summary() for o in (make_patient(), d, n)}
        self.assertIn("Blood group", summaries["Patient"])
        self.assertIn("Cardiology", summaries["Doctor"])
        self.assertIn("Ward", summaries["Nurse"])

    def test_multiple_inheritance_audit(self):
        p = make_patient()
        p.record_visit("Fever")
        self.assertEqual(len(p.audit_log), 1)
        self.assertIsInstance(p.audit_log, tuple)

    def test_doctor_fee(self):
        d = Doctor("A", "B", "Male", date(1980, 1, 1), "+23270000001",
                   specialization="ENT", license_no="L1", consultation_fee=12.5)
        self.assertEqual(d.calculate_fee(3), 37.5)
        with self.assertRaises(ValueError):
            d.consultation_fee = -1


class TestRowMapping(unittest.TestCase):
    def test_round_trip(self):
        p = make_patient(blood_group="O+", person_id=5)
        row = dict(p.to_dict(), patient_id=5)
        clone = Patient.from_row(row)
        self.assertEqual(clone.to_dict(), p.to_dict())
        self.assertEqual(clone.id, 5)


class TestAppointment(unittest.TestCase):
    def setUp(self):
        self.a = Appointment(1, 1, datetime.now() + timedelta(days=2), "Check-up")

    def test_flow(self):
        self.assertTrue(self.a.is_upcoming)
        self.a.complete()
        with self.assertRaises(ValueError):
            self.a.cancel()

    def test_reschedule_rules(self):
        self.a.cancel()
        with self.assertRaises(ValueError):
            self.a.reschedule("2030-01-01 10:00")

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            Appointment(0, 1, "2030-01-01 10:00", "x")
        with self.assertRaises(ValueError):
            Appointment(1, 1, "tomorrow", "x")


class TestMedicalRecord(unittest.TestCase):
    def test_future_date_rejected(self):
        with self.assertRaises(ValueError):
            MedicalRecord(1, 1, "Malaria", record_date=date.today() + timedelta(days=1))


class TestRegistry(unittest.TestCase):
    def test_crud(self):
        r = Registry("Patients")
        p = r.add(make_patient())
        self.assertEqual(p.id, 1)
        p.last_name = "Sesay"
        r.update(p)
        self.assertEqual(r.get(1).last_name, "Sesay")
        self.assertEqual(len(r.search("sesay")), 1)
        r.delete(1)
        self.assertEqual(len(r), 0)
        with self.assertRaises(KeyError):
            r.delete(1)


if __name__ == "__main__":
    unittest.main()
