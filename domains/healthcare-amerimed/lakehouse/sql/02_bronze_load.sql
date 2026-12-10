-- AmeriMed Healthcare: load the landing files into Bronze.
-- Upload the csv/, json/ and parquet/ folders to /Volumes/amerimed_healthcare/landing/source_data/
-- (or change the path prefix below to your landing location).
--
-- Tables are deliberately routed through different formats so you practise all three.
-- Every table exists in every format: swap the folder and FILEFORMAT to change it.
-- Columns are cast to STRING explicitly, so typed Parquet/JSON values land safely.
-- COPY INTO skips files it has already loaded ('force'='false'), so reruns are safe.

COPY INTO amerimed_healthcare.bronze.patients
FROM (
  SELECT
    CAST(patient_id AS STRING) patient_id, CAST(patient_name AS STRING) patient_name,
    CAST(patient_number AS STRING) patient_number, CAST(region AS STRING) region, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/csv/patients'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.doctors
FROM (
  SELECT
    CAST(doctor_id AS STRING) doctor_id, CAST(doctor_name AS STRING) doctor_name,
    CAST(license_number AS STRING) license_number, CAST(specialty AS STRING) specialty,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/json/doctors'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.medications
FROM (
  SELECT
    CAST(medication_id AS STRING) medication_id,
    CAST(medication_name AS STRING) medication_name,
    CAST(medication_code AS STRING) medication_code,
    CAST(unit_cost AS STRING) unit_cost, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/parquet/medications'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.encounters
FROM (
  SELECT
    CAST(encounter_id AS STRING) encounter_id, CAST(patient_id AS STRING) patient_id,
    CAST(encounter_reference AS STRING) encounter_reference,
    CAST(encounter_type AS STRING) encounter_type, CAST(status AS STRING) status,
    CAST(charge AS STRING) charge, CAST(service_units AS STRING) service_units,
    CAST(encounter_date AS STRING) encounter_date,
    CAST(started_at AS STRING) started_at, CAST(recorded_at AS STRING) recorded_at,
    CAST(note AS STRING) note, CAST(backup_note AS STRING) backup_note,
    CAST(parent_encounter_id AS STRING) parent_encounter_id,
    CAST(doctor_id AS STRING) doctor_id, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/csv/encounters'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.prescriptions
FROM (
  SELECT
    CAST(prescription_id AS STRING) prescription_id,
    CAST(encounter_id AS STRING) encounter_id,
    CAST(medication_id AS STRING) medication_id,
    CAST(prescription_reference AS STRING) prescription_reference,
    CAST(quantity AS STRING) quantity, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/json/prescriptions'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.clinics
FROM (
  SELECT
    CAST(clinic_id AS STRING) clinic_id, CAST(clinic_name AS STRING) clinic_name,
    CAST(clinic_code AS STRING) clinic_code, CAST(city AS STRING) city,
    CAST(state AS STRING) state, CAST(region AS STRING) region,
    CAST(opened_date AS STRING) opened_date, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/parquet/clinics'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.doctor_clinic_assignments
FROM (
  SELECT
    CAST(assignment_id AS STRING) assignment_id, CAST(doctor_id AS STRING) doctor_id,
    CAST(clinic_id AS STRING) clinic_id, CAST(start_date AS STRING) start_date,
    CAST(is_primary AS STRING) is_primary, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/csv/doctor_clinic_assignments'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.patient_demographics
FROM (
  SELECT
    CAST(patient_id AS STRING) patient_id, CAST(date_of_birth AS STRING) date_of_birth,
    CAST(sex AS STRING) sex, CAST(preferred_language AS STRING) preferred_language,
    CAST(phone AS STRING) phone, op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/json/patient_demographics'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.patient_addresses
FROM (
  SELECT
    CAST(address_id AS STRING) address_id, CAST(patient_id AS STRING) patient_id,
    CAST(address_type AS STRING) address_type, CAST(line1 AS STRING) line1,
    CAST(line2 AS STRING) line2, CAST(city AS STRING) city,
    CAST(state AS STRING) state, CAST(postal_code AS STRING) postal_code,
    CAST(country_code AS STRING) country_code, CAST(is_primary AS STRING) is_primary,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/parquet/patient_addresses'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.insurance_payers
FROM (
  SELECT
    CAST(payer_id AS STRING) payer_id, CAST(payer_name AS STRING) payer_name,
    CAST(payer_type AS STRING) payer_type, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/csv/insurance_payers'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.patient_coverages
FROM (
  SELECT
    CAST(coverage_id AS STRING) coverage_id, CAST(patient_id AS STRING) patient_id,
    CAST(payer_id AS STRING) payer_id, CAST(member_number AS STRING) member_number,
    CAST(start_date AS STRING) start_date, CAST(end_date AS STRING) end_date, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/json/patient_coverages'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.appointments
FROM (
  SELECT
    CAST(appointment_id AS STRING) appointment_id,
    CAST(patient_id AS STRING) patient_id, CAST(doctor_id AS STRING) doctor_id,
    CAST(clinic_id AS STRING) clinic_id, CAST(scheduled_at AS STRING) scheduled_at,
    CAST(visit_mode AS STRING) visit_mode,
    CAST(appointment_status AS STRING) appointment_status,
    CAST(encounter_id AS STRING) encounter_id, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/parquet/appointments'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.diagnoses
FROM (
  SELECT
    CAST(diagnosis_id AS STRING) diagnosis_id,
    CAST(diagnosis_code AS STRING) diagnosis_code,
    CAST(description AS STRING) description, CAST(body_system AS STRING) body_system,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/csv/diagnoses'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.encounter_diagnoses
FROM (
  SELECT
    CAST(encounter_diagnosis_id AS STRING) encounter_diagnosis_id,
    CAST(encounter_id AS STRING) encounter_id,
    CAST(diagnosis_id AS STRING) diagnosis_id,
    CAST(diagnosis_rank AS STRING) diagnosis_rank, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/json/encounter_diagnoses'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.vitals
FROM (
  SELECT
    CAST(vital_id AS STRING) vital_id, CAST(encounter_id AS STRING) encounter_id,
    CAST(recorded_at AS STRING) recorded_at, CAST(systolic_bp AS STRING) systolic_bp,
    CAST(diastolic_bp AS STRING) diastolic_bp, CAST(heart_rate AS STRING) heart_rate,
    CAST(temperature_c AS STRING) temperature_c, CAST(weight_kg AS STRING) weight_kg,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/parquet/vitals'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.claims
FROM (
  SELECT
    CAST(claim_id AS STRING) claim_id, CAST(encounter_id AS STRING) encounter_id,
    CAST(coverage_id AS STRING) coverage_id, CAST(claim_number AS STRING) claim_number,
    CAST(billed_amount AS STRING) billed_amount,
    CAST(allowed_amount AS STRING) allowed_amount,
    CAST(paid_amount AS STRING) paid_amount,
    CAST(patient_responsibility AS STRING) patient_responsibility,
    CAST(claim_status AS STRING) claim_status,
    CAST(submitted_date AS STRING) submitted_date,
    CAST(adjudicated_date AS STRING) adjudicated_date, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/csv/claims'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO amerimed_healthcare.bronze.encounter_status_history
FROM (
  SELECT
    CAST(status_history_id AS STRING) status_history_id,
    CAST(encounter_id AS STRING) encounter_id, CAST(from_status AS STRING) from_status,
    CAST(to_status AS STRING) to_status, CAST(changed_at AS STRING) changed_at, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/amerimed_healthcare/landing/source_data/json/encounter_status_history'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

-- Row counts after the initial load.
SELECT 'patients' table_name, count(*) row_count FROM amerimed_healthcare.bronze.patients
UNION ALL
SELECT 'doctors' table_name, count(*) row_count FROM amerimed_healthcare.bronze.doctors
UNION ALL
SELECT 'medications' table_name, count(*) row_count FROM amerimed_healthcare.bronze.medications
UNION ALL
SELECT 'encounters' table_name, count(*) row_count FROM amerimed_healthcare.bronze.encounters
UNION ALL
SELECT 'prescriptions' table_name, count(*) row_count FROM amerimed_healthcare.bronze.prescriptions
UNION ALL
SELECT 'clinics' table_name, count(*) row_count FROM amerimed_healthcare.bronze.clinics
UNION ALL
SELECT 'doctor_clinic_assignments' table_name, count(*) row_count FROM amerimed_healthcare.bronze.doctor_clinic_assignments
UNION ALL
SELECT 'patient_demographics' table_name, count(*) row_count FROM amerimed_healthcare.bronze.patient_demographics
UNION ALL
SELECT 'patient_addresses' table_name, count(*) row_count FROM amerimed_healthcare.bronze.patient_addresses
UNION ALL
SELECT 'insurance_payers' table_name, count(*) row_count FROM amerimed_healthcare.bronze.insurance_payers
UNION ALL
SELECT 'patient_coverages' table_name, count(*) row_count FROM amerimed_healthcare.bronze.patient_coverages
UNION ALL
SELECT 'appointments' table_name, count(*) row_count FROM amerimed_healthcare.bronze.appointments
UNION ALL
SELECT 'diagnoses' table_name, count(*) row_count FROM amerimed_healthcare.bronze.diagnoses
UNION ALL
SELECT 'encounter_diagnoses' table_name, count(*) row_count FROM amerimed_healthcare.bronze.encounter_diagnoses
UNION ALL
SELECT 'vitals' table_name, count(*) row_count FROM amerimed_healthcare.bronze.vitals
UNION ALL
SELECT 'claims' table_name, count(*) row_count FROM amerimed_healthcare.bronze.claims
UNION ALL
SELECT 'encounter_status_history' table_name, count(*) row_count FROM amerimed_healthcare.bronze.encounter_status_history;
