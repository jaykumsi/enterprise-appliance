# AmeriMed Healthcare: lakehouse project

Dataset guide: [README.md](README.md). Catalog: `amerimed_healthcare`.

## Goal

Build a Bronze → Silver → Gold pipeline for AmeriMed Healthcare and answer the business questions below from Gold.

## Part 1: Bronze and Silver (scripts provided)

Run `sql/01` to `sql/04`. Then check:

- Row counts in Bronze and Silver match the table counts in the README.
- Running `02_bronze_load.sql` and `04_silver_cdc_merge.sql` a second time changes nothing.
- Every foreign key in Silver finds its parent row (write one anti-join per relationship).

## Part 2: Data quality checks

Write one query per rule that returns the rows breaking it. All should return zero rows on this data.

- `patients`: Unique: `patient_number`; `patient_name` is not blank
- `doctors`: Unique: `license_number`; `doctor_name` is not blank
- `medications`: Unique: `medication_code`; `unit_cost >= 0`; `medication_name` is not blank
- `encounters`: Unique: `encounter_reference`; `encounter_type IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `charge >= 0`; `service_units > 0`; `parent_encounter_id IS NULL OR parent_encounter_id <> encounter_id`; `encounter_reference` is not blank
- `prescriptions`: Unique: `prescription_reference`; `quantity > 0`; `prescription_reference` is not blank
- `clinics`: Unique: `clinic_code`
- `doctor_clinic_assignments`: Unique: `doctor_id, clinic_id`
- `patient_demographics`: `sex IN ('Female','Male')`
- `patient_addresses`: Unique: `patient_id, address_type`
- `insurance_payers`: Unique: `payer_name`; `payer_type IN ('Commercial','Government')`
- `patient_coverages`: Unique: `member_number`; `end_date IS NULL OR end_date >= start_date`
- `appointments`: `appointment_status IN ('Completed','NoShow','Cancelled')`; `visit_mode IN ('InPerson','Telehealth')`; `(appointment_status = 'Completed' AND encounter_id IS NOT NULL) OR (appointment_status <> 'Completed' AND encounter_id IS NULL)`
- `diagnoses`: Unique: `diagnosis_code`
- `encounter_diagnoses`: Unique: `encounter_id, diagnosis_id`; Unique: `encounter_id, diagnosis_rank`; `diagnosis_rank BETWEEN 1 AND 3`
- `vitals`: Unique: `encounter_id`; `systolic_bp > diastolic_bp`; `heart_rate BETWEEN 30 AND 220`
- `claims`: Unique: `encounter_id`; Unique: `claim_number`; `claim_status IN ('Paid','Denied','Submitted')`; `billed_amount >= 0`; `allowed_amount IS NULL OR allowed_amount <= billed_amount`; `adjudicated_date IS NULL OR adjudicated_date >= submitted_date`
- `encounter_status_history`: Unique: `encounter_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`

## Part 3: Gold tables (`amerimed_healthcare.gold`)

Create each table, then fill it from Silver with `INSERT OVERWRITE` or `MERGE`. Exclude soft-deleted rows.

| Table | Grain and contents |
|---|---|
| `dim_patient` | One row per patient with region, first and latest encounter date and encounter count. |
| `fact_encounter` | One row per encounter with patient, doctor, type, status, charge and service units. |
| `fact_prescription` | One row per prescription with encounter date, doctor, medication and line cost (Quantity × `unit_cost`). |
| `fact_claim` | One row per claim with payer, payer type, billed, allowed, paid and days to adjudicate. |
| `fact_appointment` | One row per appointment with clinic, doctor, mode and outcome (completed / no-show / cancelled). |

## Part 4: Reports

Answer from Gold where you can. Save each query as `sql/report_NN.sql`.

1. Encounters and total charges by month and encounter type (A = office visit, B = follow-up, C = telehealth).
2. Doctor workload: encounters, distinct patients and charges per doctor.
3. Encounters with no prescription, as a count and a percentage of all encounters.
4. Top 10 medications by prescribed quantity and by estimated cost.
5. Patients with four or more encounters in 2024.
6. No-show and cancellation rate by clinic and visit mode.
7. Claim denial rate and average days to adjudicate by payer.
8. Top 10 primary diagnoses, and the share of them with a prescription.
9. Average blood pressure by age band (from `patient_demographics`) for in-person visits.

## Part 5: Change data (stretch)

Create a `batch_002` file for one table with a few `U` rows (a later `source_updated_at`), one `D` row and one repeated row from batch 001. Load it, rerun the merge and show the Change Data Feed with `table_changes('amerimed_healthcare.silver.<table>', 1)`.

## What to submit

- Your Gold DDL and transform SQL.
- The data-quality and report queries, with a screenshot or export of each result.
- A short note on one design decision (for example, how you avoided double-counting).
