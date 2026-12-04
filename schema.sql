-- Hospital Patient Record System - PostgreSQL schema
-- Run:  psql -d hospital_db -f schema.sql   (or: python -m database.init_db)

CREATE TABLE IF NOT EXISTS patients (
    patient_id        SERIAL PRIMARY KEY,
    first_name        VARCHAR(50)  NOT NULL,
    last_name         VARCHAR(50)  NOT NULL,
    gender            VARCHAR(10)  NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    date_of_birth     DATE         NOT NULL CHECK (date_of_birth <= CURRENT_DATE),
    phone             VARCHAR(20)  NOT NULL UNIQUE,
    email             VARCHAR(100) UNIQUE,
    blood_group       VARCHAR(10)  NOT NULL DEFAULT 'Unknown'
                      CHECK (blood_group IN ('A+','A-','B+','B-','AB+','AB-','O+','O-','Unknown')),
    address           TEXT,
    emergency_contact VARCHAR(20),
    created_at        TIMESTAMP    NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS doctors (
    doctor_id        SERIAL PRIMARY KEY,
    first_name       VARCHAR(50)  NOT NULL,
    last_name        VARCHAR(50)  NOT NULL,
    gender           VARCHAR(10)  NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    date_of_birth    DATE         NOT NULL CHECK (date_of_birth <= CURRENT_DATE),
    phone            VARCHAR(20)  NOT NULL UNIQUE,
    email            VARCHAR(100) UNIQUE,
    specialization   VARCHAR(100) NOT NULL,
    license_no       VARCHAR(50)  NOT NULL UNIQUE,
    consultation_fee NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (consultation_fee >= 0),
    created_at       TIMESTAMP    NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS nurses (
    nurse_id      SERIAL PRIMARY KEY,
    first_name    VARCHAR(50)  NOT NULL,
    last_name     VARCHAR(50)  NOT NULL,
    gender        VARCHAR(10)  NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    date_of_birth DATE         NOT NULL CHECK (date_of_birth <= CURRENT_DATE),
    phone         VARCHAR(20)  NOT NULL UNIQUE,
    email         VARCHAR(100) UNIQUE,
    ward          VARCHAR(100) NOT NULL,
    shift         VARCHAR(20)  NOT NULL CHECK (shift IN ('Morning', 'Afternoon', 'Night')),
    created_at    TIMESTAMP    NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id       SERIAL PRIMARY KEY,
    patient_id           INTEGER   NOT NULL REFERENCES patients(patient_id) ON DELETE RESTRICT,
    doctor_id            INTEGER   NOT NULL REFERENCES doctors(doctor_id)   ON DELETE RESTRICT,
    appointment_datetime TIMESTAMP NOT NULL,
    reason               VARCHAR(255) NOT NULL,
    status               VARCHAR(20)  NOT NULL DEFAULT 'Scheduled'
                         CHECK (status IN ('Scheduled', 'Completed', 'Cancelled')),
    created_at           TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (doctor_id, appointment_datetime)          -- no double-booking a doctor
);

CREATE TABLE IF NOT EXISTS medical_records (
    record_id   SERIAL PRIMARY KEY,
    patient_id  INTEGER NOT NULL REFERENCES patients(patient_id) ON DELETE RESTRICT,
    doctor_id   INTEGER NOT NULL REFERENCES doctors(doctor_id)   ON DELETE RESTRICT,
    record_date DATE    NOT NULL DEFAULT CURRENT_DATE CHECK (record_date <= CURRENT_DATE),
    diagnosis   VARCHAR(255) NOT NULL,
    treatment   TEXT,
    notes       TEXT,
    created_at  TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_appointments_patient ON appointments(patient_id);
CREATE INDEX IF NOT EXISTS idx_records_patient      ON medical_records(patient_id);

-- Login accounts. Passwords are stored only as salted PBKDF2 hashes, never as text.
CREATE TABLE IF NOT EXISTS users (
    user_id         SERIAL PRIMARY KEY,
    username        VARCHAR(50)  NOT NULL UNIQUE,
    password_hash   VARCHAR(256) NOT NULL,
    salt            VARCHAR(64)  NOT NULL,
    role            VARCHAR(20)  NOT NULL CHECK (role IN ('Admin', 'Doctor', 'Nurse', 'Patient')),
    doctor_id       INTEGER REFERENCES doctors(doctor_id)   ON DELETE CASCADE,
    nurse_id        INTEGER REFERENCES nurses(nurse_id)     ON DELETE CASCADE,
    patient_id      INTEGER REFERENCES patients(patient_id) ON DELETE CASCADE,
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    locked_until    TIMESTAMP,
    created_at      TIMESTAMP NOT NULL DEFAULT NOW()
);
