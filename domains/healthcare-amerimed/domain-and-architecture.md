# AmeriMed Healthcare: domain, architecture and data flow

[AmeriMed home](index.html) · [Table definitions](sql/questions/DOMAIN_GUIDE.md) · [Full data dictionary](lakehouse/README.md) · [Lakehouse project](lakehouse/PROJECT.md) · [Python practice data](python/questions/DATA_GUIDE.md) · [AWS Control Tower](control-tower.html)

This guide is the story behind the AmeriMed data. Read it once from top to bottom, then do the hands-on checklist at the end. After that you should be able to answer the interview request *"Walk me through a project you worked on"* with confidence: the business, the data model, the architecture, how data moves from source to target, and how the reports are produced.

**Contents**

1. [The business in one page](#1-the-business-in-one-page)
2. [Healthcare words you must know](#2-healthcare-words-you-must-know)
3. [The data model](#3-the-data-model)
4. [The architecture](#4-the-architecture)
5. [How data moves from source to target](#5-how-data-moves-from-source-to-target)
6. [How the reports work](#6-how-the-reports-work)
7. [Data quality and reliability](#7-data-quality-and-reliability)
8. [Interview kit](#8-interview-kit)
9. [Hands-on checklist](#9-hands-on-checklist)

---

## 1. The business in one page

**AmeriMed Healthcare** is a fictional network of clinics in four US regions (North, South, East, West). Patients visit a clinic, see a doctor, may get medications prescribed, and are charged for the visit. The company needs to know what is happening across all clinics: how many visits, how much revenue, which doctors are busiest, which visits are missing paperwork, and which charges look wrong.

### The flow of the business

1. **Register.** A new patient gets a row in `Patients` with a `PatientNumber` (the medical record number).
2. **Visit.** The patient sees a doctor: one row in `Encounters` (status Open → Pending → Closed). A follow-up visit points to the earlier one through `ParentEncounterID`.
3. **Treat.** The doctor prescribes medications: rows in `Prescriptions`, each pointing to a `Medications` catalog row.
4. **Charge.** A charge is recorded on the encounter (`Charge`, `ServiceUnits`). It can be missing (NULL) for a while.
5. **Report.** Managers see revenue, volume, missing paperwork and outliers.

### Who uses the data

| Team | What they ask | Tables they need |
|---|---|---|
| Clinic operations | How many visits per day and region? How many are still Open or Pending? | Encounters, Patients |
| Finance / revenue cycle | What did we charge per month, per doctor, per specialty? Are any charges duplicated or missing? | Encounters, Doctors |
| Pharmacy | Which medications are prescribed most? What do they cost us? | Prescriptions, Medications |
| Quality / compliance | Which encounters have no prescription or no charge? Which follow-ups point to the wrong visit? | Encounters, Prescriptions |
| Medical staff management | Workload per doctor and specialty | Encounters, Doctors |

### The core business problems this project solves

1. **One trusted copy of the clinic data** for reporting, instead of every team querying the live clinic database.
2. **Fresh data:** new visits, status changes and cancellations reach the reporting side in daily batches and in real time.
3. **Correct reports:** no lost rows, no double-counted charges, no prescriptions pointing at visits that don't exist.

> The data is synthetic (fictional companies and people). In a real company this data would be protected (PHI / HIPAA); see [section 7](#7-data-quality-and-reliability).

---

## 2. Healthcare words you must know

Interviewers in this industry use these words. Our tables use some of them directly; the others are real-world context you should recognise.

| Term | Meaning | In AmeriMed |
|---|---|---|
| Patient | The person who receives care, identified by a medical record number (MRN). | `Patients`; `PatientNumber` plays the MRN role |
| Provider | Doctor or other clinician. In the US each has an NPI (10-digit National Provider Identifier). | `Doctors`, `LicenseNumber` |
| Encounter | One interaction between a patient and a provider: office visit, ER visit, hospital stay. The central event in healthcare data. | `Encounters` (the fact table) |
| Office visit / follow-up / telehealth | In-person visit / a visit that continues an earlier one / a video or phone visit. | `EncounterType` A / B / C |
| Inpatient / outpatient / emergency | Admitted overnight / seen and sent home / ER visit. | Python data: encounter `type` |
| Follow-up visit | A visit that continues an earlier one. | `ParentEncounterID` |
| Prescription (Rx) | A medication ordered for a patient. | `Prescriptions` |
| Formulary | The list of medications an organisation stocks or covers. | `Medications` |
| Charge | The amount billed for an encounter (list price, not what was paid). | `Encounters.Charge` |
| Claim / payer / denial | The bill sent to the insurer (Medicare, Medicaid, Aetna, ...); the payer may deny it. Denial rate is a key KPI. | Python data: `CLAIMS` |
| Revenue cycle | Registration → encounter → charge capture → claim → payment → collections. | The whole flow |
| EHR / EMR | Electronic health record system (Epic, Oracle Health). The usual source system. | Our source database |
| HL7 v2 / FHIR | Standards for exchanging clinical data; FHIR is the modern REST/JSON one. | Know the names |
| ICD-10 / CPT | Diagnosis codes / procedure codes on encounters and claims. | Know the names |
| 837 / 835 | EDI files: 837 = claim sent to the payer, 835 = remittance (payment) back. | Know the names |
| PHI / HIPAA | Protected health information / the US law that protects it. | Drives masking and access rules |

---

## 3. The data model

The source is a normalised **OLTP** (transaction processing) database: 17 tables in the `healthcare` schema of SQL Server, 2,831 rows in the sample data. This is the whole source system, the way a real healthcare company has it. The SQL course questions use 5 of these tables (marked ★ below: `Patients`, `Doctors`, `Medications`, `Encounters`, `Prescriptions`); the other 12 are the systems around them (people, reference data, details, history). Every target (S3, RDS, DynamoDB, DocumentDB, the streams) gets all 17.

The scripts: [`sql/full/schema_solution.sql`](sql/full/schema_solution.sql) creates every table and [`sql/full/data_setup.sql`](sql/full/data_setup.sql) loads the rows, in SQL Server. The same data as CSV, JSON and Parquet, with a column dictionary and a Databricks project, is in the [lakehouse folder](lakehouse/README.md).

```text
Patients                 1 ──< many  Encounters               via PatientID
Encounters               1 ──< many  Encounters               via ParentEncounterID   (self-reference: links to an earlier row)
Doctors                  1 ──< many  Encounters               via DoctorID
Encounters               1 ──< many  Prescriptions            via EncounterID
Medications              1 ──< many  Prescriptions            via MedicationID
Doctors                  1 ──< many  DoctorClinicAssignments  via DoctorID
Clinics                  1 ──< many  DoctorClinicAssignments  via ClinicID
Patients                 1 ──── 1    PatientDemographics      via PatientID
Patients                 1 ──< many  PatientAddresses         via PatientID
Patients                 1 ──< many  PatientCoverages         via PatientID
InsurancePayers          1 ──< many  PatientCoverages         via PayerID
Patients                 1 ──< many  Appointments             via PatientID
Doctors                  1 ──< many  Appointments             via DoctorID
Clinics                  1 ──< many  Appointments             via ClinicID
Encounters               1 ──< many  Appointments             via EncounterID
Encounters               1 ──< many  EncounterDiagnoses       via EncounterID
Diagnoses                1 ──< many  EncounterDiagnoses       via DiagnosisID
Encounters               1 ──< many  Vitals                   via EncounterID
Encounters               1 ──< many  Claims                   via EncounterID
PatientCoverages         1 ──< many  Claims                   via CoverageID
Encounters               1 ──< many  EncounterStatusHistory   via EncounterID
```

Read each line as "one parent row has many child rows" (`1 ──── 1`: exactly one, a detail table that shares the parent's key). Every foreign key uses NO ACTION: a parent can't be deleted while children point to it.

### The tables and their grain

**Grain** means "one row = one what?". Always say the grain when you describe a table in an interview.

| Table | Kind | Grain (one row is…) | Keys | Rules (CHECK) |
|---|---|---|---|---|
| `Patients` ★ | Master | one patient | PK `PatientID`; unique `PatientNumber` | — |
| `Doctors` ★ | Master | one doctor | PK `DoctorID`; unique `LicenseNumber` | — |
| `Medications` ★ | Master | one medication in the catalog | PK `MedicationID`; unique `MedicationCode` | `UnitCost >= 0` |
| `Encounters` ★ | Transaction | one visit by one patient with one doctor | PK `EncounterID`; unique `EncounterReference` | `EncounterType IN ('A','B','C')`<br>`Status IN ('Open','Closed','Pending')`<br>`Charge >= 0`<br>`ServiceUnits > 0`<br>`ParentEncounterID IS NULL OR ParentEncounterID <> EncounterID` |
| `Prescriptions` ★ | Transaction | one medication on one encounter | PK `PrescriptionID`; unique `PrescriptionReference` | `Quantity > 0` |
| `Clinics` | Master | Primary-care clinics, one per city. | PK `ClinicID`; unique `ClinicCode` | — |
| `DoctorClinicAssignments` | Transaction | Where doctors practise. Every doctor has one primary clinic; about 30% also cover a second. | PK `AssignmentID`; unique `DoctorID, ClinicID` | — |
| `PatientDemographics` | Master | Patient demographics (1:1 with patients). All synthetic. | PK `PatientID` | `Sex IN ('Female','Male')` |
| `PatientAddresses` | Master | Postal addresses. Each patient has exactly one primary address (Home); about 30% also have a Mailing address. | PK `AddressID`; unique `PatientID, AddressType` | — |
| `InsurancePayers` | Master | Insurers. Medicare and Medicaid are government programmes; the rest are fictional plans. | PK `PayerID`; unique `PayerName` | `PayerType IN ('Commercial','Government')` |
| `PatientCoverages` | Master | Insurance coverage periods. About 8% of patients are uninsured (self-pay). Some switched plan on 2024-07-01, so match coverage to the encounter date. | PK `CoverageID`; unique `MemberNumber` | `EndDate IS NULL OR EndDate >= StartDate` |
| `Appointments` | Transaction | Scheduled visits. Every encounter has exactly one Completed appointment at one of the doctor's clinics; NoShow and Cancelled appointments have no encounter. | PK `AppointmentID` | `AppointmentStatus IN ('Completed','NoShow','Cancelled')`<br>`VisitMode IN ('InPerson','Telehealth')`<br>`(AppointmentStatus = 'Completed' AND EncounterID IS NOT NULL) OR (AppointmentStatus <> 'Completed' AND EncounterID IS NULL)` |
| `Diagnoses` | Master | Common outpatient diagnoses with ICD-10-CM codes. | PK `DiagnosisID`; unique `DiagnosisCode` | — |
| `EncounterDiagnoses` | Transaction | One to three coded diagnoses per encounter; rank 1 is the primary diagnosis. | PK `EncounterDiagnosisID`; unique `EncounterID, DiagnosisID`, `EncounterID, DiagnosisRank` | `DiagnosisRank BETWEEN 1 AND 3` |
| `Vitals` | Transaction | Vital signs taken at in-person encounters (types A and B). Telehealth (C) has none. | PK `VitalID`; unique `EncounterID` | `SystolicBp > DiastolicBp`<br>`HeartRate BETWEEN 30 AND 220` |
| `Claims` | Transaction | Insurance claims for Closed encounters of insured patients, using the coverage active on the encounter date. billed_amount = the encounter charge. Paid: allowed = paid + patient_responsibility. Denied: the patient owes the full charge. Submitted: not yet adjudicated. | PK `ClaimID`; unique `EncounterID`, `ClaimNumber` | `ClaimStatus IN ('Paid','Denied','Submitted')`<br>`BilledAmount >= 0`<br>`AllowedAmount IS NULL OR AllowedAmount <= BilledAmount`<br>`AdjudicatedDate IS NULL OR AdjudicatedDate >= SubmittedDate` |
| `EncounterStatusHistory` | Transaction | Workflow history of encounters: Pending → Open → Closed. The latest row per encounter matches its current status. Closed means documented and coded. | PK `StatusHistoryID`; unique `EncounterID, ToStatus` | `ToStatus IN ('Pending','Open','Closed')`<br>`FromStatus IS NULL OR FromStatus IN ('Pending','Open')` |

- **Master tables** (`Patients`, `Doctors`, `Medications`, `Clinics`, `PatientDemographics`, `PatientAddresses`, `InsurancePayers`, `PatientCoverages`, `Diagnoses`) change slowly. Most have no dates; the ones that do are reference data whose dates describe the thing itself (a hire date, an opening date, a validity window) or one-to-one detail tables of a master row (`1 ──── 1` above). In a warehouse they become **dimensions**.
- **Transaction tables** (`Encounters`, `Prescriptions`, `DoctorClinicAssignments`, `Appointments`, `EncounterDiagnoses`, `Vitals`, `Claims`, `EncounterStatusHistory`) have dates and grow every day. In a warehouse they become **facts**. `Encounters` is the main business event.
- **Load order** is parents first: `Patients` → `Doctors` → `Medications` → `Encounters` → `Prescriptions` → `Clinics` → `DoctorClinicAssignments` → `PatientDemographics` → `PatientAddresses` → `InsurancePayers` → `PatientCoverages` → `Appointments` → `Diagnoses` → `EncounterDiagnoses` → `Vitals` → `Claims` → `EncounterStatusHistory`. Deletes go the other way, children first. You will see this rule again in every flow below.
- **Codes in the practice data:** `EncounterType` A = office visit, B = follow-up, C = telehealth. In the large practice data all doctors practise Family Medicine (the small sample has several specialties).
- **Charge can be NULL.** NULL means *unknown* (not recorded yet), not zero. `SUM()` silently skips it, so report "charge missing" separately.
- **`EncounterReference` is messy on purpose** (`'  Alpha-One  '`, `'beta-Two'`): trim and standardise case before matching.
- **Follow-ups:** `ParentEncounterID` links a visit to an earlier one; walk the chain with a recursive CTE. A CHECK stops a visit being its own parent, but longer cycles are possible.

### The Python practice data adds the revenue cycle

The Python assignments use a richer AmeriMed dataset ([`amerimed.py`](python/questions/DATA_GUIDE.md)): PATIENTS (with insurance), PROVIDERS, ENCOUNTERS (Inpatient / Outpatient / Emergency), **CLAIMS** (payer, billed, paid, Paid / Denied / Pending) and **VITALS** (blood pressure, heart rate, temperature). Use it to talk about the revenue cycle: billed vs paid (collection rate), denial rate by payer, and clinical measurements per visit.

### Source → target naming

The source scripts are SQL Server. The AWS platform runs Postgres, so AWS Control Tower translates the model: names become snake_case and types are mapped. Defaults, CHECKs, keys and foreign keys are carried over.

| Source (SQL Server) | Target (RDS Postgres) |
|---|---|
| `[healthcare].[Encounters]` | `healthcare.encounters` in database `healthcare_amerimed` |
| `EncounterID int` | `encounter_id integer` |
| `EncounterReference nvarchar(80)` | `encounter_reference varchar(80)` |
| `Charge decimal(12,2)` | `charge numeric(12,2)` |
| `StartedAt datetime2(3)` | `started_at timestamp(3)` |
| `RecordedAt datetimeoffset(3)` | `recorded_at timestamptz(3)` |
| `Status ... DEFAULT ('Open')` | `status ... DEFAULT 'Open'` |

Download the generated script from the RDS card (**Download DDL script**) and compare it with `sql/full/schema_solution.sql`.

---

## 4. The architecture

### The big picture

```text
 SOURCE                     INGESTION                       STORAGE / SERVING                        CONSUMPTION
 ──────                     ─────────                       ─────────────────                        ───────────

                       ┌─ Batch ───────────────────┐
 Source database       │ initial load + daily      │      ┌─ S3 data lake ───────────────────┐
 (OLTP, SQL Server),   │ delta batches as files    ├────► │ landing → raw → curated →        │ ───► Athena / Spark /
 17 tables in schema   │ CSV · Parquet · JSON ·    │      │ analytics                        │      DuckDB SQL,
  healthcare           │ XML · zipped CSV          │      └──────┬───────────────────────────┘      dashboards
        │              └───────────────────────────┘             │ COPY (load from S3)
        │                                                        ▼
        │                                               ┌─ Operational stores ─────────────┐
        │                                               │ Amazon RDS (Postgres)  relational│ ───► SQL reports
        │                                               │ Amazon DynamoDB        key-value │ ───► APIs / apps
        │                                               │ Amazon DocumentDB      documents │
        │                                               └──────────────────────────────────┘
        │              ┌─ Real-time (CDC) ─────────┐
        └─ changes ──► │ change events             │
                       │  ├► Amazon MSK (Kafka)    ├────► consumers (alerts, apps) and
                       │  ├► Amazon SQS            │      archive to S3 landing zone
                       │  └► Kinesis Data Streams  │      (stream/ · sqs/ · kinesis/)
                       └───────────────────────────┘

 CONTROL PLANE: the AWS Control Tower page + control-tower-api create every resource, run the loads,
 run the stream and produce the reports. Everything runs locally in Docker on Floci (an AWS emulator).
```

### Every component and why it is there

| Layer | Component | AmeriMed name | Why it exists |
|---|---|---|---|
| Source | SQL Server OLTP database | schema `healthcare` | Where the business writes data. Optimised for many small writes, not for reports. |
| Batch ingestion | S3 landing-zone bucket | `s3://healthcare-amerimed-landing-zone` | The drop zone for files exported from the source: one initial (full) load, then delta (incremental) batches. |
| Data lake zones | S3 zone buckets | `healthcare-amerimed-raw`, `-curated`, `-analytics` | The medallion layers (bronze/silver/gold): as received → cleaned and de-duplicated → report-ready. |
| Relational store | Amazon RDS for PostgreSQL | database `healthcare_amerimed` on instance `tinitiate-rds` | A full relational copy with all keys and FKs, for SQL reporting and joins. |
| Key-value store | Amazon DynamoDB | one table per source table, e.g. `healthcare-amerimed-encounters` | Fast lookups by key for apps. Each foreign key gets a global secondary index. |
| Document store | Amazon DocumentDB (MongoDB-compatible) | one collection per table, with a JSON-schema validator | Flexible JSON documents for apps; validators enforce types and allowed values. |
| Streaming log | Amazon MSK (Kafka) | topics `healthcare-amerimed.healthcare.<table>`, 3 partitions | Company-wide event backbone: many teams read the same changes; replayable for 7 days. |
| Queue | Amazon SQS | `healthcare-amerimed-changes` (Standard), `…-changes.fifo`, `…-landing-events`, each with a dead-letter queue | Work items that exactly one worker should process, e.g. "a new file arrived, load it". |
| Streaming log (AWS-native) | Kinesis Data Streams | `healthcare-amerimed-changes`, 2 shards | Same idea as Kafka with no brokers to manage; feeds Lambda / Firehose. |
| Control plane | AWS Control Tower page + `control-tower-api` (Python, FastAPI) | the **AWS Control Tower** tab | Creates resources, runs loads and streams, shows reports. |
| Environment | Docker Compose + Floci | `enterprise-appliance-docker/` | Emulates AWS locally: no account, no cost. Same APIs (boto3, aws cli) as real AWS. |

### Why batch **and** streaming?

- **Batch** (files in S3) is simple, cheap and easy to reload: good for history, large volumes and the data warehouse. Latency: hours (once a day).
- **Streaming** (CDC events) delivers each change within seconds: good for alerts, live dashboards and keeping other systems in sync.
- Real companies usually run both: streaming for freshness, batch for completeness and reprocessing (a **lambda architecture**; doing everything from the stream is a **kappa architecture**).

### Why three databases?

Each target is chosen for its **access pattern**:

| Question | Best target |
|---|---|
| "Totals by month and region, joined across 17 tables" | RDS Postgres (SQL, joins) or the S3 analytics zone (Athena) |
| "Show encounter 1042 to the app in 5 ms" | DynamoDB (key lookup) |
| "Store the whole encounter with its child rows nested inside, as one JSON document" | DocumentDB |

---

## 5. How data moves from source to target

There are six flows. Learn them in this order.

### Flow 1 — Initial (full) load: source → S3 → RDS

```text
 source tables ──export──► s3://healthcare-amerimed-landing-zone/csv/small/initial/
                       ├── patients/part-00000.csv
                       ├── doctors/part-00000.csv
                       ├── medications/part-00000.csv
                       ├── encounters/part-00000.csv   (… part-00099 for Large)
                       ├── prescriptions/part-00000.csv
                       ├── clinics/part-00000.csv
                       ├── doctor_clinic_assignments/part-00000.csv
                       ├── patient_demographics/part-00000.csv
                       ├── patient_addresses/part-00000.csv
                       ├── insurance_payers/part-00000.csv
                       ├── patient_coverages/part-00000.csv
                       ├── appointments/part-00000.csv
                       ├── diagnoses/part-00000.csv
                       ├── encounter_diagnoses/part-00000.csv
                       ├── vitals/part-00000.csv
                       ├── claims/part-00000.csv
                       ├── encounter_status_history/part-00000.csv
                       └── _manifest.json   ← every file: table, row count, size
                                        │
                                        ▼  COPY, parent tables first
                  RDS healthcare_amerimed: patients → doctors → medications → encounters → prescriptions → clinics → doctor_clinic_assignments → patient_demographics → patient_addresses → insurance_payers → patient_coverages → appointments → diagnoses → encounter_diagnoses → vitals → claims → encounter_status_history
```

1. **Extract:** every row of every table is written to the landing zone as part files, in the format you choose (CSV, Parquet, JSON Lines, XML or zipped CSV). Path: `<format>/<size>/initial/<table>/part-NNNNN.<ext>`.
2. **Manifest:** `_manifest.json` lists each file with its table, row count and size. The loader and the reports trust the manifest, so they can check that every file arrived and every row was loaded.
3. **Load:** RDS empties the tables, then COPYs the files **parent-first**, so every foreign key finds its parent. This is what `aws_s3.table_import_from_s3` does on real RDS.
4. **Sizes:** Small ≈ 200 records, Medium ≈ 100,000, Large ≈ 1,000,000 (S3 and DocumentDB). Master tables stay small; transaction tables grow. Big tables are split into 10 or 100 files so they can be loaded in parallel.

### Flow 2 — Incremental (delta) loads: what changed since yesterday

Every delta batch is a set of files under `<format>/<size>/delta/batch-NNNN/<table>/`. Each row carries three extra columns:

| Column | Meaning |
|---|---|
| `change_type` | `INSERT`, `UPDATE` or `DELETE` |
| `change_ts` | when the change happened |
| `batch_id` | which batch it belongs to |

A batch is about **70% inserts** (new `Encounters` rows with their child rows, and a few new master rows), **20% updates** (a status moves on, an amount is corrected) and **10% deletes** (a cancelled `Encounters` row is removed together with its child rows). Every table gets at least one insert, update and delete in every batch.

Applying a batch to the target, in **one transaction**:

1. Insert the `INSERT` rows, **parent tables first**.
2. Replace the `UPDATE` rows by primary key (the last update per row wins).
3. Delete the `DELETE` rows, **child tables first**.

If anything fails, the transaction rolls back and the batch can be run again: the load is **idempotent**. Batches are applied **in order**; the loader records which batches it has applied so it never applies one twice. The same logic is in [`rds_load_from_s3.py`](https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/clients/rds_load_from_s3.py), which you can download from the RDS card and read.

### Flow 3 — Real-time change data capture (CDC): source → Kafka / SQS / Kinesis

Instead of waiting for tomorrow's file, every change is published as soon as it happens, as a **change event**. In a real company a CDC tool (Debezium, AWS DMS) reads the database's transaction log; here the **Real-time change stream** card produces the events.

A AmeriMed change event, when encounter 1042 is closed (values are illustrative):

```json
{
  "op": "u",
  "before": null,
  "after": {
    "encounter_id": 1042,
    "patient_id": 17,
    "encounter_reference": "Echo-1042",
    "encounter_type": "B",
    "status": "Closed",
    "charge": 180.0,
    "service_units": 2,
    "encounter_date": "2024-03-07",
    "parent_encounter_id": null,
    "doctor_id": 3
  },
  "ts_ms": 1795926193710,
  "source": {
    "company": "healthcare-amerimed",
    "db": "healthcare_amerimed",
    "schema": "healthcare",
    "table": "encounters",
    "snapshot": false,
    "seq": 1424
  }
}
```

- `op`: `r` snapshot read, `c` insert, `u` update, `d` delete. `after` is the new row; for a delete, `before` holds the deleted row.
- `source.seq` rises by one with every event: it gives the overall order and lets consumers remove duplicates.
- **Snapshot first, then changes.** The stream first publishes every existing row once (`op: "r"`), then live changes. A new consumer builds its tables from the snapshot and then applies the changes.

Where each event goes, and how order is kept **per row**:

| Destination | Name | Ordering key | Notes |
|---|---|---|---|
| Kafka (MSK) | topic `healthcare-amerimed.healthcare.encounters` (one per table) | message key = primary key `{"encounter_id":1042}` → same partition | Master tables (`patients`, `doctors`, `medications`, `clinics`, `patient_demographics`, `patient_addresses`, `insurance_payers`, `patient_coverages`, `diagnoses`) are **compacted** topics (latest value per key); a delete is followed by a **tombstone** (null value). Transaction topics keep 7 days. |
| SQS FIFO | `healthcare-amerimed-changes.fifo` | `MessageGroupId = encounters:1042` | Each message processed by one worker, then deleted. 3 failures → dead-letter queue. |
| SQS Standard | `healthcare-amerimed-changes` | none (best effort) | At-least-once, may arrive out of order: sort by `seq`. |
| Kinesis | `healthcare-amerimed-changes` (one stream, 2 shards) | partition key `encounters:1042` → same shard | Plain log, no compaction. Consumers keep checkpoints (KCL: in DynamoDB). |

**Safe order inside each micro-batch:** inserts parent-first, then updates, then deletes child-first. A consumer that applies events in the order received never breaks a foreign key.

### Flow 4 — Stream → data lake (archive to S3)

Kafka, SQS and Kinesis are not long-term storage. To keep history for analytics, events are written to S3 as files, partitioned by table, date and hour:

```text
 Kafka   ─ Kafka Connect S3 sink style ─► stream/<format>/encounters/date=2024-03-07/hour=14/encounters+<partition>+<offset>.parquet
 SQS     ─ SQS-triggered Lambda style  ─► sqs/<queue>/<format>/encounters/date=…/hour=…/…
 Kinesis ─ Amazon Data Firehose style  ─► kinesis/<format>/encounters/date=…/hour=…/…
```

- **Commit after write.** The archiver saves its position (Kafka offset, Kinesis checkpoint, SQS delete) only **after** the file is safely in S3. If it crashes, it redoes the work: **at-least-once**, never lost. Duplicates are removed later using `seq`.
- **Logs vs queue:** Kafka and Kinesis keep the messages, so you can delete the archive and rebuild it. Archiving SQS **empties the queue**.
- `date=`/`hour=` folders are **Hive-style partitions**: Athena, Spark and DuckDB turn them into columns, so a query for one day reads only that day's files.

```sql
-- DuckDB, straight from Floci's S3 (see the Docker README for the SET lines)
SELECT change_type, count(*)
FROM read_parquet('s3://healthcare-amerimed-landing-zone/stream/parquet/encounters/*/*/*.parquet', hive_partitioning = true)
GROUP BY change_type;
```

### Flow 5 — Event-driven ingestion: S3 → SQS → loader

Every new file in the landing zone sends an S3 "object created" event to `healthcare-amerimed-landing-events`. A loader receives the message, loads the file named in it (bucket + key), then deletes the message. No polling, no schedule: **the file's arrival triggers the load**. If the loader fails 3 times, the message goes to the dead-letter queue for someone to inspect.

### Flow 6 — Through the lake zones: landing → raw → curated → analytics

AWS Control Tower fills the **landing** zone. Moving data through the other zones is the students' own job (Glue, Spark, Athena, DuckDB or Python):

| Step | From → to | What happens | AmeriMed example |
|---|---|---|---|
| Ingest | landing → raw | Copy as received, add load metadata (file name, load time). Never change the data. | `aws s3 cp s3://healthcare-amerimed-landing-zone/csv/ s3://healthcare-amerimed-raw/csv/ --recursive` |
| Clean & conform | raw → curated | Fix types, trim and standardise text, de-duplicate on `seq`, apply deltas (latest row per key, drop deleted keys), validate FKs. Store as Parquet. | `encounter_reference = UPPER(TRIM(...))`; one current row per `encounter_id` |
| Model | curated → analytics | Build report-ready tables: facts and dimensions (a **star schema**) and pre-aggregated summaries. | the star schema below |

```text
                 dim_date
                    │
 dim_patient ── fact_encounter ── dim_doctor          grain: one encounter
                    │                                  measures: charge, service_units
              fact_prescription ── dim_medication      grain: one prescription line
                                                       measures: quantity, line_cost = quantity × unit_cost
```

---

## 6. How the reports work

There are two kinds of reports. Be ready to talk about both.

### 6a. Business reports (what managers read)

They run on the curated / analytics data (Athena, DuckDB) or on the RDS copy (SQL). The logic is the same. Examples in Postgres SQL on the RDS copy (`localhost:7001`, database `healthcare_amerimed`):

**1. Monthly revenue and volume by specialty**

```sql
SELECT date_trunc('month', e.encounter_date)::date AS month,
       d.specialty,
       count(*)                                   AS encounters,
       sum(e.charge)                              AS total_charge,       -- NULL charges are skipped
       count(*) FILTER (WHERE e.charge IS NULL)   AS charge_missing
FROM healthcare.encounters e
JOIN healthcare.doctors d ON d.doctor_id = e.doctor_id
GROUP BY 1, 2
ORDER BY 1, 2;
```

**2. Encounters without a prescription (an anti-join)**

```sql
SELECT e.encounter_id, e.encounter_reference, e.status
FROM healthcare.encounters e
WHERE NOT EXISTS (SELECT 1 FROM healthcare.prescriptions p WHERE p.encounter_id = e.encounter_id);
```

**3. Medication cost per encounter (aggregate the child first)**

```sql
WITH rx AS (
  SELECT p.encounter_id, sum(p.quantity * m.unit_cost) AS medication_cost
  FROM healthcare.prescriptions p
  JOIN healthcare.medications m ON m.medication_id = p.medication_id
  GROUP BY p.encounter_id)
SELECT e.encounter_id, e.charge, coalesce(rx.medication_cost, 0) AS medication_cost
FROM healthcare.encounters e
LEFT JOIN rx ON rx.encounter_id = e.encounter_id;
```

Aggregating prescriptions **before** joining avoids the **fan-out** bug: join encounters to prescriptions first and then `SUM(e.charge)`, and an encounter with three prescriptions has its charge counted three times. This is the "avoid repeated encounter charges" problem in the SQL assignments.

**Other reports the business asks for**

| Report | Logic in one line |
|---|---|
| Open / Pending backlog by region | `encounters` joined to `patients`, `WHERE status <> 'Closed'`, group by `region` |
| Doctor workload | encounters and `sum(service_units)` per doctor per week |
| Follow-up chains | recursive CTE on `parent_encounter_id` |
| Patients with no visits | anti-join `patients` → `encounters` |
| Top medications | `count(*)`, `sum(quantity)` per medication, `RANK()` over the totals |
| Denial rate by payer (Python data) | `Denied` claims ÷ all claims, per payer |

### 6b. Platform reports (how engineers prove the pipeline works)

Every card on the **AWS Control Tower** page has a **Report** tab. These answer *"did the data arrive, and is it complete?"*

| Report | What it shows | How it is computed |
|---|---|---|
| **RDS** | tables, rows and size per table, columns, foreign keys, database size | `count(*)` and `pg_total_relation_size()` per table, `pg_database_size()` for the database; columns and keys come from the data model |
| **DynamoDB** | items per table, key, indexes, loads applied | DynamoDB `DescribeTable` and the load history |
| **DocumentDB** | documents, size and indexes per collection | collection statistics |
| **S3 bucket report** | buckets, objects, size and records; records per table (initial and delta); every load folder | lists the buckets and reads each folder's `_manifest.json` (it never opens the data files, so it's fast) |
| **Stream report** (Kafka, SQS, Kinesis) | messages per topic and partition with snapshot / insert / update / delete / tombstone counts; SQS waiting, in-flight, delayed; Kinesis records per shard and table; the newest messages | runs the client program [`stream_report.py`](https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/clients/stream_report.py) |
| **Change stream** | snapshot rows, events sent, held-back changes, recent runs, files in the three S3 archives | the stream's own counters |

**How the stream report works, step by step** (a good "explain some code" answer):

```text
 Run report (page) ──POST /api/companies/healthcare-amerimed/stream/report──► control-tower-api
        │                                                    runs stream_report.report() in the background
        ▼
 1. Kafka:   boto3 "kafka" client → find cluster tinitiate-msk → get bootstrap brokers
             confluent-kafka consumer → assign every partition of every healthcare-amerimed.* topic
             → read from the beginning → count op r/c/u/d and tombstones, per topic and partition
             (assign, don't subscribe, and commit nothing → no consumer group is created, nothing changes)
 2. SQS:     boto3 get_queue_attributes → waiting / in-flight / delayed per queue
             (never receives: a receive counts as a delivery attempt and could push messages to the DLQ)
 3. Kinesis: boto3 list_shards → get_shard_iterator(TRIM_HORIZON) → get_records → count per shard and table
             (saves no checkpoint)
        │
        ▼
 Result saved in the control_tower_exports volume ──GET …/stream/report──► Report tabs on the Kafka, SQS and Kinesis cards
```

- **boto3 cannot read Kafka messages.** boto3 talks to AWS management APIs (find the MSK cluster). Messages use Kafka's own protocol, so a Kafka client (`confluent-kafka`) reads them.
- **It is read-only by design.** Reading Kafka and Kinesis doesn't change them; reading SQS would, so the report only counts SQS.
- **Kafka shows more messages than SQS or Kinesis** because each delete on a Kafka topic is followed by a tombstone. Example: a 198-row snapshot plus 300 changes, 52 of them deletes → Kafka 550, SQS and Kinesis 498 each.
- **Reconciliation.** Snapshot rows + inserts − deletes per table should equal the row count in the target. That is how you prove source and target match.

```bash
pip install boto3 confluent-kafka
python clients/stream_report.py healthcare-amerimed --show 3
```

---

## 7. Data quality and reliability

These are the points that separate a junior answer from a senior one.

| Topic | What can go wrong | How this platform handles it |
|---|---|---|
| **Referential integrity** | A child row arrives before its parent, or a parent is deleted while children remain | Inserts parent-first, deletes child-first, in batches and in the stream. Every FK stays enabled. |
| **Duplicates** | All three services deliver **at least once**; a crashed consumer re-reads | Each event has `source.seq`; curated keeps one row per key (latest `seq`). Delta batches are applied once, tracked by `batch_id`. |
| **Ordering** | An update processed before its insert | Partition / shard / message-group key = the row's primary key, so one row's changes stay in order. |
| **Poison messages** | One bad message blocks a worker forever | SQS moves it to the dead-letter queue after 3 tries; redrive after the fix. |
| **Partial loads** | The job dies halfway through a batch | One transaction per batch; offsets/checkpoints saved only after the write. Re-running is safe. |
| **Completeness** | A file is missing or truncated | `_manifest.json` row counts vs rows loaded; the bucket report and the RDS report. |
| **Fan-out joins** | A parent amount is summed after joining to its child rows, so it is counted once per child | Aggregate child tables first, or sum at the parent's grain (see the reports above). |
| **NULLs** | NULL treated as 0, or silently skipped | Report missing values separately; `SUM` skips NULLs, `COUNT(col)` ≠ `COUNT(*)`. |
| **Messy text** | `' Alpha-One '` vs `'ALPHA-ONE'` don't match | Trim and standardise case in the curated zone. |
| **Schema translation** | SQL Server types don't exist in Postgres | Automated DDL translation; compare with the original script. |
| **PHI / HIPAA** (real world) | Patient names, dates of birth and visit details leak to analysts or logs | Encrypt at rest and in transit (KMS, TLS), least-privilege IAM, mask or tokenise names, emails and phone numbers in curated/analytics, audit access (CloudTrail), keep PHI out of logs. |

---

## 8. Interview kit

> **Be honest about where you did this.** Say it was a hands-on project on a simulated AWS environment during your training. Interviewers respect that, and the depth below is what they are actually testing.

### The 60-second pitch

> "I worked on a data platform for a healthcare clinic network. The source was an OLTP database with patients, doctors, medications, encounters and prescriptions; encounters are the central fact. I built two ingestion paths on AWS. The batch path exports a full load and then daily delta files to an S3 landing zone in CSV and Parquet and loads them into RDS Postgres parent-first, one transaction per batch, so foreign keys always hold and a failed batch can simply be re-run. The real-time path publishes change events, like Debezium CDC, to Kafka on MSK, SQS and Kinesis, keyed by primary key so each row's changes stay in order, and archives them to S3 partitioned by date and hour. On top we produce business reports, such as monthly revenue by specialty and encounters missing prescriptions, and pipeline reports that reconcile counts between source, S3, the streams and the database."

### The 2-minute deep dive (whiteboard order)

1. **Business:** what AmeriMed does; the flow of the business; who reads the reports.
2. **Model:** draw the 17 tables; say the grain of `Encounters`; masters vs transactions.
3. **Batch flow:** source → S3 landing (initial + deltas, manifest) → RDS (COPY, parent-first, one transaction per batch).
4. **Streaming flow:** CDC events → Kafka / SQS / Kinesis → archive to S3 (`date=`/`hour=`).
5. **Lake zones:** landing → raw → curated (dedupe, apply deltas) → analytics (star schema).
6. **Reports:** one business report (report 1 above), one pipeline report (stream report, reconciliation).
7. **Reliability:** at-least-once + dedupe on `seq`, ordering by key, DLQ, idempotent reloads.

### Questions you will be asked, with model answers

**Q: A report shows revenue too high. How do you debug it?**
First suspect a fan-out join: joining encounters to prescriptions before summing charges multiplies them. Aggregate the child table first, or sum at the encounter grain. Then check for duplicate events not removed by `seq`.

**Q: How do you treat a NULL charge?**
As unknown, not zero. Totals skip it, so the report shows a separate "charge missing" count, and the data team follows up with the clinic.

**Q: How would you protect patient data?**
Treat it as PHI under HIPAA: encryption at rest and in transit, least-privilege IAM, tokenise identifiers in analytics, keep PHI out of logs, audit access with CloudTrail, and give analysts de-identified data.

**Q: What is the grain of your main fact table?**
One row per one visit by one patient with one doctor. Prescriptions is a separate fact at the grain of one medication on one encounter.

**Q: How did you handle incremental loads?**
Each delta file carries `change_type`, `change_ts` and `batch_id`. We apply a batch in one transaction: inserts parent-first, updates by primary key keeping the last one, deletes child-first. Batches are applied in order and recorded, so re-running is safe.

**Q: Why load parents first and delete children first?**
Because of foreign keys. `Prescriptions`, `Appointments`, `EncounterDiagnoses`, `Vitals`, `Claims`, `EncounterStatusHistory` needs its `Encounters` row to exist, and `Encounters` needs its master rows. Deleting in the other direction would leave orphans or be rejected.

**Q: What is CDC and why use it instead of daily files?**
Change data capture publishes each insert, update and delete as an event, usually by reading the database log, so other systems get changes in seconds without querying the source. Files are still useful for history and reprocessing.

**Q: Kafka vs Kinesis vs SQS: which would you pick?**
Kafka (MSK) when many teams need the same events and replay matters. Kinesis for an AWS-native log with no brokers, feeding Lambda or Firehose. SQS when each message is a job for exactly one worker, like "load this file". Kafka and Kinesis are logs (reading doesn't delete); SQS is a queue (the consumer deletes).

**Q: How do you keep events for the same row in order?**
The message key is the primary key. Kafka sends the same key to the same partition, Kinesis the same partition key (`encounters:1042`) to the same shard, and SQS FIFO keeps one message group in order. Order is guaranteed per key, not globally.

**Q: How do you handle duplicates?**
All three services deliver at least once. Every event has a sequence number (`source.seq`); the curated layer keeps the latest version per primary key, which makes reprocessing idempotent.

**Q: What happens when a consumer keeps failing on one message?**
On SQS, after 3 receives without a delete the message moves to the dead-letter queue, so the rest keeps flowing; fix the bug and redrive. On Kafka the consumer decides: retry, skip, or write to an error topic.

**Q: What are compacted topics and tombstones?**
A compacted topic keeps only the latest value per key; we used it for master tables like `patients`, `doctors`. A tombstone is a message with a null value, sent after a delete, which tells compaction to remove the key.

**Q: Why Parquet in the lake?**
Columnar and compressed: a Large load is roughly 140 MB as CSV but under 20 MB as Parquet. Queries read only the columns they need, and types are preserved.

**Q: How did you partition the S3 data?**
By table, then `date=YYYY-MM-DD/hour=HH`. Athena, Spark and DuckDB use those folders as partition columns, so a query for one day reads only that day's files.

**Q: How do you prove the target matches the source?**
Row counts per table from the manifests vs the target tables, snapshot + inserts − deletes per table for the stream, and business checks such as monthly totals in both places.

**Q: How would you scale this?**
More Kafka partitions or Kinesis shards (per-key order still holds), many part files loaded in parallel, Glue or EMR (Spark) for the curated layer, Athena or Redshift for analytics, and orchestration with Step Functions or Airflow (MWAA) with alerts on failures and freshness.

**Q: What would you do differently?**
Add a schema registry (Avro/Protobuf) so producers can't break consumers; data-quality checks as a pipeline step (Great Expectations / Glue Data Quality); SCD Type 2 history for master data; real CDC (Debezium / DMS) on the source log.

### Numbers to remember

| Fact | Value |
|---|---|
| Source tables | 17 (9 master, 8 transaction) |
| Main event table | `Encounters` (key `EncounterID`) |
| Load sizes (S3 / DocumentDB) | Small ≈ 200, Medium ≈ 100,000, Large ≈ 1,000,000 records |
| Delta mix | ~70% inserts, ~20% updates, ~10% deletes |
| Kafka | 1 topic per table, 3 partitions, 7-day retention (masters compacted) |
| Kinesis | 1 stream, 2 shards, 7-day retention |
| SQS | Standard + FIFO + landing-events, DLQ after 3 tries, 30 s visibility, 4-day retention |
| Stream rate | 1 to 1,000 events per second |

---

## 9. Hands-on checklist

Do these once on the **AWS Control Tower** tab (Docker setup: [`enterprise-appliance-docker/README.md`](https://github.com/jaykumsi/enterprise-appliance/blob/main/enterprise-appliance-docker/README.md)). Then you can say *"I did this"* and describe what you saw.

- [ ] **RDS:** Create data model; download the DDL and compare it with `sql/full/schema_solution.sql`.
- [ ] **S3:** Create the landing-zone bucket; create a Small initial load in CSV and Parquet; open `_manifest.json`.
- [ ] **S3:** Generate two delta batches; open a `encounters` delta file and find an INSERT, an UPDATE and a DELETE.
- [ ] **RDS:** Load initial data from S3, then apply the delta batches; check the RDS **Report** tab.
- [ ] **Kafka, SQS, Kinesis:** create the topics, queues and stream.
- [ ] **Change stream:** publish the snapshot, then **Publish N changes** with 25; **Peek** a `encounters` event and read `op`, `after` and `seq`.
- [ ] **Kafka:** Read next 100 twice; watch the lag go down while the message count stays the same.
- [ ] **SQS:** Receive and delete 10 (count drops for good); Fail one message until it lands in the DLQ; move it back.
- [ ] **Deliver to data lake:** Deliver now from Kafka in Parquet; find `stream/parquet/encounters/date=…/hour=…/`.
- [ ] **Reports:** Run the stream report; explain why Kafka has more messages than SQS.
- [ ] **SQL:** run the business reports in [section 6a](#6a-business-reports-what-managers-read) against RDS (`localhost:7001`).
- [ ] **Explain it:** give the 60-second pitch out loud, then draw the architecture from memory.
