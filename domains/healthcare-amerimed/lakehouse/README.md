# AmeriMed Healthcare (Healthcare)

A primary-care provider. Patients have encounters with doctors, and some encounters produce prescriptions.

**[Download the complete dataset (zip)](../lakehouse.zip)**: CSV, JSON, Parquet, SQL and this guide.

| | |
|---|---|
| Company | AmeriMed Healthcare |
| Curriculum domain | `healthcare` (same tables and keys as the SQL course) |
| Tables | 17: 5 from the SQL course, 12 added for the project |
| Rows | 2,831 |
| Formats | CSV, newline-delimited JSON, Parquet (same rows in each) |
| Source system | `EHR`, batch `BATCH_20260101_001` |
| Databricks catalog | `amerimed_healthcare` |

## What to do with it

Start with [PROJECT.md](PROJECT.md). It lists the Gold tables and reports to build.

## Data model

```mermaid
erDiagram
    PATIENTS ||--o{ ENCOUNTERS : "patient_id"
    DOCTORS ||--o{ ENCOUNTERS : "doctor_id"
    ENCOUNTERS ||--o{ PRESCRIPTIONS : "encounter_id"
    MEDICATIONS ||--o{ PRESCRIPTIONS : "medication_id"
    DOCTORS ||--o{ DOCTOR_CLINIC_ASSIGNMENTS : "doctor_id"
    CLINICS ||--o{ DOCTOR_CLINIC_ASSIGNMENTS : "clinic_id"
    PATIENTS ||--|| PATIENT_DEMOGRAPHICS : "patient_id"
    PATIENTS ||--o{ PATIENT_ADDRESSES : "patient_id"
    PATIENTS ||--o{ PATIENT_COVERAGES : "patient_id"
    INSURANCE_PAYERS ||--o{ PATIENT_COVERAGES : "payer_id"
    PATIENTS ||--o{ APPOINTMENTS : "patient_id"
    DOCTORS ||--o{ APPOINTMENTS : "doctor_id"
    CLINICS ||--o{ APPOINTMENTS : "clinic_id"
    ENCOUNTERS ||--o{ APPOINTMENTS : "encounter_id"
    ENCOUNTERS ||--o{ ENCOUNTER_DIAGNOSES : "encounter_id"
    DIAGNOSES ||--o{ ENCOUNTER_DIAGNOSES : "diagnosis_id"
    ENCOUNTERS ||--o{ VITALS : "encounter_id"
    ENCOUNTERS ||--o{ CLAIMS : "encounter_id"
    PATIENT_COVERAGES ||--o{ CLAIMS : "coverage_id"
    ENCOUNTERS ||--o{ ENCOUNTER_STATUS_HISTORY : "encounter_id"
    PATIENTS {
        int patient_id PK
    }
    DOCTORS {
        int doctor_id PK
    }
    MEDICATIONS {
        int medication_id PK
    }
    ENCOUNTERS {
        int encounter_id PK
        int patient_id FK
        int parent_encounter_id FK
        int doctor_id FK
    }
    PRESCRIPTIONS {
        int prescription_id PK
        int encounter_id FK
        int medication_id FK
    }
    CLINICS {
        int clinic_id PK
    }
    DOCTOR_CLINIC_ASSIGNMENTS {
        int assignment_id PK
        int doctor_id FK
        int clinic_id FK
    }
    PATIENT_DEMOGRAPHICS {
        int patient_id PK, FK
    }
    PATIENT_ADDRESSES {
        int address_id PK
        int patient_id FK
    }
    INSURANCE_PAYERS {
        int payer_id PK
    }
    PATIENT_COVERAGES {
        int coverage_id PK
        int patient_id FK
        int payer_id FK
    }
    APPOINTMENTS {
        int appointment_id PK
        int patient_id FK
        int doctor_id FK
        int clinic_id FK
        int encounter_id FK
    }
    DIAGNOSES {
        int diagnosis_id PK
    }
    ENCOUNTER_DIAGNOSES {
        int encounter_diagnosis_id PK
        int encounter_id FK
        int diagnosis_id FK
    }
    VITALS {
        int vital_id PK
        int encounter_id FK
    }
    CLAIMS {
        int claim_id PK
        int encounter_id FK
        int coverage_id FK
    }
    ENCOUNTER_STATUS_HISTORY {
        int status_history_id PK
        int encounter_id FK
    }
```

## Tables

Tables marked **Course** are the ones used in the SQL course assignments, unchanged. The **Added** tables extend the same company and join to the course tables by key.

| Table | Source | Rows | Primary key | Description |
|---|---|---:|---|---|
| [`patients`](#patients) | Course (Patients) | 100 | `patient_id` | Synthetic patients; one patient may have several encounters. |
| [`doctors`](#doctors) | Course (Doctors) | 50 | `doctor_id` | One doctor is assigned to each encounter in this simplified teaching model. |
| [`medications`](#medications) | Course (Medications) | 50 | `medication_id` | Synthetic catalog for relational practice; no clinical dosing guidance. |
| [`encounters`](#encounters) | Course (Encounters) | 240 | `encounter_id` | The main business event. The optional parent ID links an event to a related earlier event. |
| [`prescriptions`](#prescriptions) | Course (Prescriptions) | 164 | `prescription_id` | A prescription links one encounter to one medication; multiple prescriptions may belong to an encounter. |
| [`clinics`](#clinics) | Added | 25 | `clinic_id` | Primary-care clinics, one per city. |
| [`doctor_clinic_assignments`](#doctor-clinic-assignments) | Added | 65 | `assignment_id` | Where doctors practise. Every doctor has one primary clinic; about 30% also cover a second. |
| [`patient_demographics`](#patient-demographics) | Added | 100 | `patient_id` | Patient demographics (1:1 with patients). All synthetic. |
| [`patient_addresses`](#patient-addresses) | Added | 129 | `address_id` | Postal addresses. Each patient has exactly one primary address (Home); about 30% also have a Mailing address. |
| [`insurance_payers`](#insurance-payers) | Added | 7 | `payer_id` | Insurers. Medicare and Medicaid are government programmes; the rest are fictional plans. |
| [`patient_coverages`](#patient-coverages) | Added | 95 | `coverage_id` | Insurance coverage periods. About 8% of patients are uninsured (self-pay). Some switched plan on 2024-07-01, so match coverage to the encounter date. |
| [`appointments`](#appointments) | Added | 315 | `appointment_id` | Scheduled visits. Every encounter has exactly one Completed appointment at one of the doctor's clinics; NoShow and Cancelled appointments have no encounter. |
| [`diagnoses`](#diagnoses) | Added | 20 | `diagnosis_id` | Common outpatient diagnoses with ICD-10-CM codes. |
| [`encounter_diagnoses`](#encounter-diagnoses) | Added | 399 | `encounter_diagnosis_id` | One to three coded diagnoses per encounter; rank 1 is the primary diagnosis. |
| [`vitals`](#vitals) | Added | 219 | `vital_id` | Vital signs taken at in-person encounters (types A and B). Telehealth (C) has none. |
| [`claims`](#claims) | Added | 181 | `claim_id` | Insurance claims for Closed encounters of insured patients, using the coverage active on the encounter date. billed_amount = the encounter charge. Paid: allowed = paid + patient_responsibility. Denied: the patient owes the full charge. Submitted: not yet adjudicated. |
| [`encounter_status_history`](#encounter-status-history) | Added | 672 | `status_history_id` | Workflow history of encounters: Pending → Open → Closed. The latest row per encounter matches its current status. Closed means documented and coded. |

## Business rules

Follow patients through encounters with doctors and medications prescribed. Report encounters without prescriptions and avoid repeated encounter charges.

`encounter_type` A=office visit, B=follow-up, C=telehealth. All doctors practice Family Medicine. Medication rows and quantities are illustrative, not prescribing instructions.

- Amounts on header rows are already totals. Do not multiply them by package, unit or item counts.
- Every foreign key matches a parent row. NULLs are real NULLs, not zero.
- All data is fictional. Emails use example.com. Amounts are illustrative training values.

## Column dictionary

### patients

| Column | Type | Null | Notes |
|---|---|---|---|
| `patient_id` | INT | No | Primary key |
| `patient_name` | STRING | No |  |
| `patient_number` | STRING | No |  |
| `region` | STRING | No |  |

Rules: Unique: `patient_number`; `patient_name` is not blank.

### doctors

| Column | Type | Null | Notes |
|---|---|---|---|
| `doctor_id` | INT | No | Primary key |
| `doctor_name` | STRING | No |  |
| `license_number` | STRING | No |  |
| `specialty` | STRING | No |  |

Rules: Unique: `license_number`; `doctor_name` is not blank.

### medications

| Column | Type | Null | Notes |
|---|---|---|---|
| `medication_id` | INT | No | Primary key |
| `medication_name` | STRING | No |  |
| `medication_code` | STRING | No |  |
| `unit_cost` | DECIMAL(12,2) | No |  |

Rules: Unique: `medication_code`; `unit_cost >= 0`; `medication_name` is not blank.

### encounters

| Column | Type | Null | Notes |
|---|---|---|---|
| `encounter_id` | INT | No | Primary key |
| `patient_id` | INT | No | → `patients.patient_id` |
| `encounter_reference` | STRING | No |  |
| `encounter_type` | STRING | No |  |
| `status` | STRING | No |  |
| `charge` | DECIMAL(12,2) | Yes |  |
| `service_units` | INT | No |  |
| `encounter_date` | DATE | No |  |
| `started_at` | TIMESTAMP | No |  |
| `recorded_at` | TIMESTAMP | No |  |
| `note` | STRING | Yes |  |
| `backup_note` | STRING | Yes |  |
| `parent_encounter_id` | INT | Yes | → `encounters.encounter_id` |
| `doctor_id` | INT | No | → `doctors.doctor_id` |

Rules: Unique: `encounter_reference`; `encounter_type IN ('A','B','C')`; `status IN ('Open','Closed','Pending')`; `charge >= 0`; `service_units > 0`; `parent_encounter_id IS NULL OR parent_encounter_id <> encounter_id`; `encounter_reference` is not blank.

### prescriptions

| Column | Type | Null | Notes |
|---|---|---|---|
| `prescription_id` | INT | No | Primary key |
| `encounter_id` | INT | No | → `encounters.encounter_id` |
| `medication_id` | INT | No | → `medications.medication_id` |
| `prescription_reference` | STRING | No |  |
| `quantity` | INT | No |  |

Rules: Unique: `prescription_reference`; `quantity > 0`; `prescription_reference` is not blank.

### clinics

| Column | Type | Null | Notes |
|---|---|---|---|
| `clinic_id` | INT | No | Primary key |
| `clinic_name` | STRING | No |  |
| `clinic_code` | STRING | No |  |
| `city` | STRING | No |  |
| `state` | STRING | No |  |
| `region` | STRING | No |  |
| `opened_date` | DATE | No |  |

Rules: Unique: `clinic_code`.

### doctor_clinic_assignments

| Column | Type | Null | Notes |
|---|---|---|---|
| `assignment_id` | INT | No | Primary key |
| `doctor_id` | INT | No | → `doctors.doctor_id` |
| `clinic_id` | INT | No | → `clinics.clinic_id` |
| `start_date` | DATE | No |  |
| `is_primary` | BOOLEAN | No |  |

Rules: Unique: `doctor_id, clinic_id`.

### patient_demographics

| Column | Type | Null | Notes |
|---|---|---|---|
| `patient_id` | INT | No | Primary key; → `patients.patient_id` |
| `date_of_birth` | DATE | No |  |
| `sex` | STRING | No |  |
| `preferred_language` | STRING | No |  |
| `phone` | STRING | No |  |

Rules: `sex IN ('Female','Male')`.

### patient_addresses

| Column | Type | Null | Notes |
|---|---|---|---|
| `address_id` | INT | No | Primary key |
| `patient_id` | INT | No | → `patients.patient_id` |
| `address_type` | STRING | No |  |
| `line1` | STRING | No |  |
| `line2` | STRING | Yes |  |
| `city` | STRING | No |  |
| `state` | STRING | No |  |
| `postal_code` | STRING | No |  |
| `country_code` | STRING | No |  |
| `is_primary` | BOOLEAN | No |  |

Rules: Unique: `patient_id, address_type`.

### insurance_payers

| Column | Type | Null | Notes |
|---|---|---|---|
| `payer_id` | INT | No | Primary key |
| `payer_name` | STRING | No |  |
| `payer_type` | STRING | No |  |

Rules: Unique: `payer_name`; `payer_type IN ('Commercial','Government')`.

### patient_coverages

| Column | Type | Null | Notes |
|---|---|---|---|
| `coverage_id` | INT | No | Primary key |
| `patient_id` | INT | No | → `patients.patient_id` |
| `payer_id` | INT | No | → `insurance_payers.payer_id` |
| `member_number` | STRING | No |  |
| `start_date` | DATE | No |  |
| `end_date` | DATE | Yes |  |

Rules: Unique: `member_number`; `end_date IS NULL OR end_date >= start_date`.

### appointments

| Column | Type | Null | Notes |
|---|---|---|---|
| `appointment_id` | INT | No | Primary key |
| `patient_id` | INT | No | → `patients.patient_id` |
| `doctor_id` | INT | No | → `doctors.doctor_id` |
| `clinic_id` | INT | No | → `clinics.clinic_id` |
| `scheduled_at` | TIMESTAMP | No |  |
| `visit_mode` | STRING | No |  |
| `appointment_status` | STRING | No |  |
| `encounter_id` | INT | Yes | → `encounters.encounter_id` |

Rules: `appointment_status IN ('Completed','NoShow','Cancelled')`; `visit_mode IN ('InPerson','Telehealth')`; `(appointment_status = 'Completed' AND encounter_id IS NOT NULL) OR (appointment_status <> 'Completed' AND encounter_id IS NULL)`.

### diagnoses

| Column | Type | Null | Notes |
|---|---|---|---|
| `diagnosis_id` | INT | No | Primary key |
| `diagnosis_code` | STRING | No |  |
| `description` | STRING | No |  |
| `body_system` | STRING | No |  |

Rules: Unique: `diagnosis_code`.

### encounter_diagnoses

| Column | Type | Null | Notes |
|---|---|---|---|
| `encounter_diagnosis_id` | INT | No | Primary key |
| `encounter_id` | INT | No | → `encounters.encounter_id` |
| `diagnosis_id` | INT | No | → `diagnoses.diagnosis_id` |
| `diagnosis_rank` | INT | No |  |

Rules: Unique: `encounter_id, diagnosis_id`; Unique: `encounter_id, diagnosis_rank`; `diagnosis_rank BETWEEN 1 AND 3`.

### vitals

| Column | Type | Null | Notes |
|---|---|---|---|
| `vital_id` | INT | No | Primary key |
| `encounter_id` | INT | No | → `encounters.encounter_id` |
| `recorded_at` | TIMESTAMP | No |  |
| `systolic_bp` | INT | No |  |
| `diastolic_bp` | INT | No |  |
| `heart_rate` | INT | No |  |
| `temperature_c` | DECIMAL(4,1) | No |  |
| `weight_kg` | DECIMAL(5,1) | No |  |

Rules: Unique: `encounter_id`; `systolic_bp > diastolic_bp`; `heart_rate BETWEEN 30 AND 220`.

### claims

| Column | Type | Null | Notes |
|---|---|---|---|
| `claim_id` | INT | No | Primary key |
| `encounter_id` | INT | No | → `encounters.encounter_id` |
| `coverage_id` | INT | No | → `patient_coverages.coverage_id` |
| `claim_number` | STRING | No |  |
| `billed_amount` | DECIMAL(12,2) | No |  |
| `allowed_amount` | DECIMAL(12,2) | Yes |  |
| `paid_amount` | DECIMAL(12,2) | Yes |  |
| `patient_responsibility` | DECIMAL(12,2) | Yes |  |
| `claim_status` | STRING | No |  |
| `submitted_date` | DATE | No |  |
| `adjudicated_date` | DATE | Yes |  |

Rules: Unique: `encounter_id`; Unique: `claim_number`; `claim_status IN ('Paid','Denied','Submitted')`; `billed_amount >= 0`; `allowed_amount IS NULL OR allowed_amount <= billed_amount`; `adjudicated_date IS NULL OR adjudicated_date >= submitted_date`.

### encounter_status_history

| Column | Type | Null | Notes |
|---|---|---|---|
| `status_history_id` | INT | No | Primary key |
| `encounter_id` | INT | No | → `encounters.encounter_id` |
| `from_status` | STRING | Yes |  |
| `to_status` | STRING | No |  |
| `changed_at` | TIMESTAMP | No |  |

Rules: Unique: `encounter_id, to_status`; `to_status IN ('Pending','Open','Closed')`; `from_status IS NULL OR from_status IN ('Pending','Open')`.

### CDC envelope (every table)

| Column | Meaning |
|---|---|
| `op` | `I` insert, `U` update, `D` delete. The initial load is all `I`. |
| `source_updated_at` | When the source system changed the row (UTC). Latest wins in Silver. |
| `source_system` | Name of the system that sent the row. |
| `source_batch_id` | Delivery the row arrived in. (Named source_batch_id so it never clashes with a business column such as pharma `batches.batch_id`.) |

## Files

```text
healthcare/
├── README.md        this guide
├── PROJECT.md       the assignment
├── csv/<table>/<table>_batch_001.csv
├── json/<table>/<table>_batch_001.json      (one JSON object per line)
├── parquet/<table>/<table>_batch_001.parquet
└── sql/
    ├── 01_bronze_ddl.sql        catalog, landing volume and Bronze tables
    ├── 02_bronze_load.sql       COPY INTO from the landing volume
    ├── 03_silver_ddl.sql        typed Silver tables
    └── 04_silver_cdc_merge.sql  dedupe + MERGE with soft deletes
```

Format sizes: CSV 287.5 KB, JSON 766.2 KB, Parquet 146.6 KB.

## Run it on Databricks

1. Run `sql/01_bronze_ddl.sql`. It creates the `amerimed_healthcare` catalog and the landing volume.
2. Upload the `csv`, `json` and `parquet` folders to `/Volumes/amerimed_healthcare/landing/source_data/`.
3. Run `sql/02_bronze_load.sql` and check the row counts match the table above.
4. Run `sql/03_silver_ddl.sql`, then `sql/04_silver_cdc_merge.sql`.
5. Build Gold from [PROJECT.md](PROJECT.md).

Other engines: the CSV files load into PostgreSQL, SQL Server, Snowflake or DuckDB as-is. For SQL Server, the course `schema_solution.sql` creates matching tables with the course column names.
