"""Console demo of every OOP concept used in the project (runs without a database).

    python demo.py
"""
from datetime import date, datetime, timedelta
from abc import ABC

from models import Appointment, Doctor, Nurse, Patient, Person
from services.registry import Registry


def heading(text):
    print(f"\n{'=' * 64}\n{text}\n{'=' * 64}")


def main():
    heading("TASK 2 - Classes and objects (instance, class and static methods)")
    patient = Patient("Fatmata", "Kamara", "Female", date(1994, 3, 12), "+23276000001",
                      blood_group="O+", address="Wilberforce, Freetown")
    doctor = Doctor("Sorie", "Jalloh", "Male", date(1978, 5, 9), "+23288000101",
                    specialization="Cardiology", license_no="sl-med-1001",
                    consultation_fee=250)
    nurse = Nurse("Isatu", "Bah", "Female", date(1991, 2, 14), "+23299000201",
                  ward="Maternity", shift="Morning")
    appointment = Appointment(1, 1, datetime.now() + timedelta(days=1), "Chest pain follow-up")
    print("Instance method  :", doctor.calculate_fee(visits=3))
    print("Static method    :", Person.validate_phone("+23276000001"), Person.validate_phone("abc"))
    print("Class method     : people created so far =", Person.total_created())

    heading("TASK 3 - Data structures (dictionary registry + tuples)")
    registry = Registry("Patients")
    registry.add(patient)
    registry.add(Patient("Mohamed", "Sesay", "Male", date(1987, 11, 2), "+23277000002", blood_group="A+"))
    print(registry.display())
    patient.phone = "+23276999999"
    registry.update(patient)
    print("After update, search 'sesay':", registry.search("sesay"))
    registry.delete(2)
    print("After delete :", len(registry), "patient left")
    print("Tuple identity:", patient.identity, "| blood groups:", Patient.BLOOD_GROUPS[:3], "...")

    heading("TASK 4 - Encapsulation (private variables, getters, setters, @property)")
    try:
        print("Direct access :", patient.__phone)
    except AttributeError as exc:
        print("Direct access blocked ->", exc)
    print("Name-mangled attribute exists:", hasattr(patient, "_Person__phone"))
    for bad in ("12", "hello"):
        try:
            patient.phone = bad
        except ValueError as exc:
            print(f"Setter rejected {bad!r} ->", exc)
    print("Computed property age:", patient.age)

    heading("TASK 5 - Inheritance (single, multiple, hierarchical, super())")
    print("MRO of Doctor:", " -> ".join(c.__name__ for c in Doctor.__mro__))
    print("Single       : Patient is a Person ->", isinstance(patient, Person))
    print("Hierarchical : Patient, Doctor, Nurse all inherit from Person")
    print("Multiple     : Doctor inherits Person AND Auditable")
    patient.record_visit("Chest pain")
    doctor.log_action("Signed medical record #1")
    print("Audit log    :", patient.audit_log)
    print("super() in __str__:", patient)

    heading("TASK 6 - Polymorphism and abstract classes")
    try:
        Person("A", "B", "Male", date(2000, 1, 1), "+23270000000")
    except TypeError as exc:
        print("Cannot instantiate abstract Person ->", exc)
    print("Same method call, different behaviour:")
    for person in (patient, doctor, nurse):
        print(person.display_card())

    heading("Appointment behaviour")
    print(appointment)
    appointment.complete()
    try:
        appointment.cancel()
    except ValueError as exc:
        print("Business rule ->", exc)


if __name__ == "__main__":
    main()
