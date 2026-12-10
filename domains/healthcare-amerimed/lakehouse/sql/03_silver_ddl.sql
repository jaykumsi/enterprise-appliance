-- AmeriMed Healthcare: Silver tables. Typed, deduplicated current state per business key.
-- Change Data Feed keeps row-level history for downstream Gold jobs.
CREATE SCHEMA IF NOT EXISTS amerimed_healthcare.silver;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.patients (
  patient_id INT NOT NULL, patient_name STRING, patient_number STRING, region STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.doctors (
  doctor_id INT NOT NULL, doctor_name STRING, license_number STRING, specialty STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.medications (
  medication_id INT NOT NULL, medication_name STRING, medication_code STRING,
  unit_cost DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.encounters (
  encounter_id INT NOT NULL, patient_id INT, encounter_reference STRING,
  encounter_type STRING, status STRING, charge DECIMAL(12,2), service_units INT,
  encounter_date DATE, started_at TIMESTAMP, recorded_at TIMESTAMP, note STRING,
  backup_note STRING, parent_encounter_id INT, doctor_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.prescriptions (
  prescription_id INT NOT NULL, encounter_id INT, medication_id INT,
  prescription_reference STRING, quantity INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.clinics (
  clinic_id INT NOT NULL, clinic_name STRING, clinic_code STRING, city STRING,
  state STRING, region STRING, opened_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.doctor_clinic_assignments (
  assignment_id INT NOT NULL, doctor_id INT, clinic_id INT, start_date DATE,
  is_primary BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.patient_demographics (
  patient_id INT NOT NULL, date_of_birth DATE, sex STRING, preferred_language STRING,
  phone STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.patient_addresses (
  address_id INT NOT NULL, patient_id INT, address_type STRING, line1 STRING,
  line2 STRING, city STRING, state STRING, postal_code STRING, country_code STRING,
  is_primary BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.insurance_payers (
  payer_id INT NOT NULL, payer_name STRING, payer_type STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.patient_coverages (
  coverage_id INT NOT NULL, patient_id INT, payer_id INT, member_number STRING,
  start_date DATE, end_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.appointments (
  appointment_id INT NOT NULL, patient_id INT, doctor_id INT, clinic_id INT,
  scheduled_at TIMESTAMP, visit_mode STRING, appointment_status STRING, encounter_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.diagnoses (
  diagnosis_id INT NOT NULL, diagnosis_code STRING, description STRING,
  body_system STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.encounter_diagnoses (
  encounter_diagnosis_id INT NOT NULL, encounter_id INT, diagnosis_id INT,
  diagnosis_rank INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.vitals (
  vital_id INT NOT NULL, encounter_id INT, recorded_at TIMESTAMP, systolic_bp INT,
  diastolic_bp INT, heart_rate INT, temperature_c DECIMAL(4,1), weight_kg DECIMAL(5,1),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.claims (
  claim_id INT NOT NULL, encounter_id INT, coverage_id INT, claim_number STRING,
  billed_amount DECIMAL(12,2), allowed_amount DECIMAL(12,2), paid_amount DECIMAL(12,2),
  patient_responsibility DECIMAL(12,2), claim_status STRING, submitted_date DATE,
  adjudicated_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS amerimed_healthcare.silver.encounter_status_history (
  status_history_id INT NOT NULL, encounter_id INT, from_status STRING,
  to_status STRING, changed_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);
