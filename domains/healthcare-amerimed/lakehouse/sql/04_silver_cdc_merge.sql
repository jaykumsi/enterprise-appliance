-- AmeriMed Healthcare: Bronze to Silver CDC merge. Safe to rerun.
--   I/U: insert or replace with the latest image per key
--   D  : keep the row with is_deleted = true (soft delete)
-- Only a newer source_updated_at replaces a Silver row, so replaying a batch changes nothing.
-- Timestamps without an offset are UTC.

CREATE OR REPLACE TEMP VIEW stg_patients AS
SELECT
  try_cast(patient_id AS INT) AS patient_id,
  nullif(trim(patient_name), '') AS patient_name,
  nullif(trim(patient_number), '') AS patient_number,
  nullif(trim(region), '') AS region, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.patients
WHERE try_cast(patient_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(patient_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.patients t USING stg_patients s ON t.patient_id = s.patient_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_doctors AS
SELECT
  try_cast(doctor_id AS INT) AS doctor_id,
  nullif(trim(doctor_name), '') AS doctor_name,
  nullif(trim(license_number), '') AS license_number,
  nullif(trim(specialty), '') AS specialty, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.doctors
WHERE try_cast(doctor_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(doctor_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.doctors t USING stg_doctors s ON t.doctor_id = s.doctor_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_medications AS
SELECT
  try_cast(medication_id AS INT) AS medication_id,
  nullif(trim(medication_name), '') AS medication_name,
  nullif(trim(medication_code), '') AS medication_code,
  try_cast(unit_cost AS DECIMAL(12,2)) AS unit_cost, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.medications
WHERE try_cast(medication_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(medication_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.medications t USING stg_medications s ON t.medication_id = s.medication_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_encounters AS
SELECT
  try_cast(encounter_id AS INT) AS encounter_id,
  try_cast(patient_id AS INT) AS patient_id,
  nullif(trim(encounter_reference), '') AS encounter_reference,
  nullif(trim(encounter_type), '') AS encounter_type,
  nullif(trim(status), '') AS status, try_cast(charge AS DECIMAL(12,2)) AS charge,
  try_cast(service_units AS INT) AS service_units,
  try_cast(encounter_date AS DATE) AS encounter_date,
  try_cast(started_at AS TIMESTAMP) AS started_at,
  try_cast(recorded_at AS TIMESTAMP) AS recorded_at, nullif(trim(note), '') AS note,
  nullif(trim(backup_note), '') AS backup_note,
  try_cast(parent_encounter_id AS INT) AS parent_encounter_id,
  try_cast(doctor_id AS INT) AS doctor_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.encounters
WHERE try_cast(encounter_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(encounter_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.encounters t USING stg_encounters s ON t.encounter_id = s.encounter_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_prescriptions AS
SELECT
  try_cast(prescription_id AS INT) AS prescription_id,
  try_cast(encounter_id AS INT) AS encounter_id,
  try_cast(medication_id AS INT) AS medication_id,
  nullif(trim(prescription_reference), '') AS prescription_reference,
  try_cast(quantity AS INT) AS quantity, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.prescriptions
WHERE try_cast(prescription_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(prescription_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.prescriptions t USING stg_prescriptions s ON t.prescription_id = s.prescription_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_clinics AS
SELECT
  try_cast(clinic_id AS INT) AS clinic_id,
  nullif(trim(clinic_name), '') AS clinic_name,
  nullif(trim(clinic_code), '') AS clinic_code, nullif(trim(city), '') AS city,
  nullif(trim(state), '') AS state, nullif(trim(region), '') AS region,
  try_cast(opened_date AS DATE) AS opened_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.clinics
WHERE try_cast(clinic_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(clinic_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.clinics t USING stg_clinics s ON t.clinic_id = s.clinic_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_doctor_clinic_assignments AS
SELECT
  try_cast(assignment_id AS INT) AS assignment_id,
  try_cast(doctor_id AS INT) AS doctor_id, try_cast(clinic_id AS INT) AS clinic_id,
  try_cast(start_date AS DATE) AS start_date,
  try_cast(is_primary AS BOOLEAN) AS is_primary, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.doctor_clinic_assignments
WHERE try_cast(assignment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(assignment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.doctor_clinic_assignments t USING stg_doctor_clinic_assignments s ON t.assignment_id = s.assignment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_patient_demographics AS
SELECT
  try_cast(patient_id AS INT) AS patient_id,
  try_cast(date_of_birth AS DATE) AS date_of_birth, nullif(trim(sex), '') AS sex,
  nullif(trim(preferred_language), '') AS preferred_language,
  nullif(trim(phone), '') AS phone, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.patient_demographics
WHERE try_cast(patient_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(patient_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.patient_demographics t USING stg_patient_demographics s ON t.patient_id = s.patient_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_patient_addresses AS
SELECT
  try_cast(address_id AS INT) AS address_id, try_cast(patient_id AS INT) AS patient_id,
  nullif(trim(address_type), '') AS address_type, nullif(trim(line1), '') AS line1,
  nullif(trim(line2), '') AS line2, nullif(trim(city), '') AS city,
  nullif(trim(state), '') AS state, nullif(trim(postal_code), '') AS postal_code,
  nullif(trim(country_code), '') AS country_code,
  try_cast(is_primary AS BOOLEAN) AS is_primary, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.patient_addresses
WHERE try_cast(address_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(address_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.patient_addresses t USING stg_patient_addresses s ON t.address_id = s.address_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_insurance_payers AS
SELECT
  try_cast(payer_id AS INT) AS payer_id, nullif(trim(payer_name), '') AS payer_name,
  nullif(trim(payer_type), '') AS payer_type, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.insurance_payers
WHERE try_cast(payer_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(payer_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.insurance_payers t USING stg_insurance_payers s ON t.payer_id = s.payer_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_patient_coverages AS
SELECT
  try_cast(coverage_id AS INT) AS coverage_id,
  try_cast(patient_id AS INT) AS patient_id, try_cast(payer_id AS INT) AS payer_id,
  nullif(trim(member_number), '') AS member_number,
  try_cast(start_date AS DATE) AS start_date, try_cast(end_date AS DATE) AS end_date,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.patient_coverages
WHERE try_cast(coverage_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(coverage_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.patient_coverages t USING stg_patient_coverages s ON t.coverage_id = s.coverage_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_appointments AS
SELECT
  try_cast(appointment_id AS INT) AS appointment_id,
  try_cast(patient_id AS INT) AS patient_id, try_cast(doctor_id AS INT) AS doctor_id,
  try_cast(clinic_id AS INT) AS clinic_id,
  try_cast(scheduled_at AS TIMESTAMP) AS scheduled_at,
  nullif(trim(visit_mode), '') AS visit_mode,
  nullif(trim(appointment_status), '') AS appointment_status,
  try_cast(encounter_id AS INT) AS encounter_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.appointments
WHERE try_cast(appointment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(appointment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.appointments t USING stg_appointments s ON t.appointment_id = s.appointment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_diagnoses AS
SELECT
  try_cast(diagnosis_id AS INT) AS diagnosis_id,
  nullif(trim(diagnosis_code), '') AS diagnosis_code,
  nullif(trim(description), '') AS description,
  nullif(trim(body_system), '') AS body_system, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.diagnoses
WHERE try_cast(diagnosis_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(diagnosis_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.diagnoses t USING stg_diagnoses s ON t.diagnosis_id = s.diagnosis_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_encounter_diagnoses AS
SELECT
  try_cast(encounter_diagnosis_id AS INT) AS encounter_diagnosis_id,
  try_cast(encounter_id AS INT) AS encounter_id,
  try_cast(diagnosis_id AS INT) AS diagnosis_id,
  try_cast(diagnosis_rank AS INT) AS diagnosis_rank, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.encounter_diagnoses
WHERE try_cast(encounter_diagnosis_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(encounter_diagnosis_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.encounter_diagnoses t USING stg_encounter_diagnoses s ON t.encounter_diagnosis_id = s.encounter_diagnosis_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_vitals AS
SELECT
  try_cast(vital_id AS INT) AS vital_id, try_cast(encounter_id AS INT) AS encounter_id,
  try_cast(recorded_at AS TIMESTAMP) AS recorded_at,
  try_cast(systolic_bp AS INT) AS systolic_bp,
  try_cast(diastolic_bp AS INT) AS diastolic_bp,
  try_cast(heart_rate AS INT) AS heart_rate,
  try_cast(temperature_c AS DECIMAL(4,1)) AS temperature_c,
  try_cast(weight_kg AS DECIMAL(5,1)) AS weight_kg, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.vitals
WHERE try_cast(vital_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(vital_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.vitals t USING stg_vitals s ON t.vital_id = s.vital_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_claims AS
SELECT
  try_cast(claim_id AS INT) AS claim_id, try_cast(encounter_id AS INT) AS encounter_id,
  try_cast(coverage_id AS INT) AS coverage_id,
  nullif(trim(claim_number), '') AS claim_number,
  try_cast(billed_amount AS DECIMAL(12,2)) AS billed_amount,
  try_cast(allowed_amount AS DECIMAL(12,2)) AS allowed_amount,
  try_cast(paid_amount AS DECIMAL(12,2)) AS paid_amount,
  try_cast(patient_responsibility AS DECIMAL(12,2)) AS patient_responsibility,
  nullif(trim(claim_status), '') AS claim_status,
  try_cast(submitted_date AS DATE) AS submitted_date,
  try_cast(adjudicated_date AS DATE) AS adjudicated_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.claims
WHERE try_cast(claim_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(claim_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.claims t USING stg_claims s ON t.claim_id = s.claim_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_encounter_status_history AS
SELECT
  try_cast(status_history_id AS INT) AS status_history_id,
  try_cast(encounter_id AS INT) AS encounter_id,
  nullif(trim(from_status), '') AS from_status,
  nullif(trim(to_status), '') AS to_status,
  try_cast(changed_at AS TIMESTAMP) AS changed_at, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM amerimed_healthcare.bronze.encounter_status_history
WHERE try_cast(status_history_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(status_history_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO amerimed_healthcare.silver.encounter_status_history t USING stg_encounter_status_history s ON t.status_history_id = s.status_history_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
