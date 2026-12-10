-- AmeriMed Healthcare: Bronze tables (Databricks / Spark SQL).
-- Replace `amerimed_healthcare` if you use another catalog.
CREATE CATALOG IF NOT EXISTS amerimed_healthcare;
CREATE SCHEMA IF NOT EXISTS amerimed_healthcare.landing;
CREATE VOLUME IF NOT EXISTS amerimed_healthcare.landing.source_data;
CREATE SCHEMA IF NOT EXISTS amerimed_healthcare.bronze;

-- Bronze keeps every source value as a string, plus the CDC envelope and load metadata.
-- Typing and validation happen in Silver.

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.patients (
  patient_id STRING, patient_name STRING, patient_number STRING, region STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.doctors (
  doctor_id STRING, doctor_name STRING, license_number STRING, specialty STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.medications (
  medication_id STRING, medication_name STRING, medication_code STRING, unit_cost STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.encounters (
  encounter_id STRING, patient_id STRING, encounter_reference STRING,
  encounter_type STRING, status STRING, charge STRING, service_units STRING,
  encounter_date STRING, started_at STRING, recorded_at STRING, note STRING,
  backup_note STRING, parent_encounter_id STRING, doctor_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.prescriptions (
  prescription_id STRING, encounter_id STRING, medication_id STRING,
  prescription_reference STRING, quantity STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.clinics (
  clinic_id STRING, clinic_name STRING, clinic_code STRING, city STRING, state STRING,
  region STRING, opened_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.doctor_clinic_assignments (
  assignment_id STRING, doctor_id STRING, clinic_id STRING, start_date STRING,
  is_primary STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.patient_demographics (
  patient_id STRING, date_of_birth STRING, sex STRING, preferred_language STRING,
  phone STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.patient_addresses (
  address_id STRING, patient_id STRING, address_type STRING, line1 STRING,
  line2 STRING, city STRING, state STRING, postal_code STRING, country_code STRING,
  is_primary STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.insurance_payers (
  payer_id STRING, payer_name STRING, payer_type STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.patient_coverages (
  coverage_id STRING, patient_id STRING, payer_id STRING, member_number STRING,
  start_date STRING, end_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.appointments (
  appointment_id STRING, patient_id STRING, doctor_id STRING, clinic_id STRING,
  scheduled_at STRING, visit_mode STRING, appointment_status STRING, encounter_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.diagnoses (
  diagnosis_id STRING, diagnosis_code STRING, description STRING, body_system STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.encounter_diagnoses (
  encounter_diagnosis_id STRING, encounter_id STRING, diagnosis_id STRING,
  diagnosis_rank STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.vitals (
  vital_id STRING, encounter_id STRING, recorded_at STRING, systolic_bp STRING,
  diastolic_bp STRING, heart_rate STRING, temperature_c STRING, weight_kg STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.claims (
  claim_id STRING, encounter_id STRING, coverage_id STRING, claim_number STRING,
  billed_amount STRING, allowed_amount STRING, paid_amount STRING,
  patient_responsibility STRING, claim_status STRING, submitted_date STRING,
  adjudicated_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS amerimed_healthcare.bronze.encounter_status_history (
  status_history_id STRING, encounter_id STRING, from_status STRING, to_status STRING,
  changed_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;
