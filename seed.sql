-- Sample data (fictional) so the application has something to show.
INSERT INTO patients (first_name, last_name, gender, date_of_birth, phone, email, blood_group, address, emergency_contact) VALUES
 ('Fatmata', 'Kamara', 'Female', '1994-03-12', '+23276000001', 'fatmata.kamara@example.org', 'O+', 'Wilberforce, Freetown', '+23276000011'),
 ('Mohamed', 'Sesay',  'Male',   '1987-11-02', '+23277000002', NULL,                         'A+', 'Kissy, Freetown',       '+23277000012'),
 ('Aminata', 'Conteh', 'Female', '2015-07-21', '+23278000003', NULL,                         'B+', 'Lumley, Freetown',      '+23278000013'),
 ('Abdul',   'Turay',  'Male',   '1969-01-30', '+23279000004', NULL,                         'AB-','Goderich, Freetown',    NULL);

INSERT INTO doctors (first_name, last_name, gender, date_of_birth, phone, email, specialization, license_no, consultation_fee) VALUES
 ('Sorie',   'Jalloh', 'Male',   '1978-05-09', '+23288000101', 'sorie.jalloh@example.org',   'Cardiology',  'SL-MED-1001', 250.00),
 ('Mariama', 'Koroma', 'Female', '1983-09-17', '+23288000102', 'mariama.koroma@example.org', 'Paediatrics', 'SL-MED-1002', 150.00);

INSERT INTO nurses (first_name, last_name, gender, date_of_birth, phone, email, ward, shift) VALUES
 ('Isatu',   'Bah',       'Female', '1991-02-14', '+23299000201', NULL, 'Maternity',  'Morning'),
 ('Alhaji',  'Mansaray',  'Male',   '1989-08-25', '+23299000202', NULL, 'Emergency',  'Night');

INSERT INTO appointments (patient_id, doctor_id, appointment_datetime, reason, status) VALUES
 ((SELECT patient_id FROM patients WHERE phone = '+23276000001'),
  (SELECT doctor_id  FROM doctors  WHERE license_no = 'SL-MED-1001'),
  date_trunc('hour', NOW()) + INTERVAL '1 day 2 hours', 'Chest pain follow-up', 'Scheduled'),
 ((SELECT patient_id FROM patients WHERE phone = '+23278000003'),
  (SELECT doctor_id  FROM doctors  WHERE license_no = 'SL-MED-1002'),
  date_trunc('hour', NOW()) + INTERVAL '2 days 3 hours', 'Routine vaccination check', 'Scheduled');

INSERT INTO medical_records (patient_id, doctor_id, record_date, diagnosis, treatment, notes) VALUES
 ((SELECT patient_id FROM patients WHERE phone = '+23277000002'),
  (SELECT doctor_id  FROM doctors  WHERE license_no = 'SL-MED-1001'),
  CURRENT_DATE - 14, 'Hypertension (stage 1)', 'Lifestyle changes; amlodipine 5 mg daily', 'Review in 4 weeks.');
