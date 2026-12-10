# Full practice data — amerimed_full.py

[All topics](README.md) · [Small practice data](DATA_GUIDE.md)

The full AmeriMed source system: the same 17 tables and rows as the SQL Server scripts and the lakehouse files, as Python lists of dicts. Copy [amerimed_full.py](amerimed_full.py) next to your answer file and use `from amerimed_full import *`. Columns are snake_case; money is float, flags are bool, dates and timestamps are ISO strings (`datetime.fromisoformat` reads them) and missing values are `None`.

**17 tables, 2831 rows.**

## How the tables join

```text
PATIENTS 1 ── 1 PATIENT_DEMOGRAPHICS          (patient_id)
PATIENTS 1 ── * PATIENT_ADDRESSES             (patient_id; one is_primary per patient)
PATIENTS 1 ── * PATIENT_COVERAGES * ── 1 INSURANCE_PAYERS   (patient_id, payer_id; end_date None = still active)
PATIENTS 1 ── * APPOINTMENTS * ── 1 DOCTORS, * ── 1 CLINICS  (Completed appointments carry encounter_id)
PATIENTS 1 ── * ENCOUNTERS * ── 1 DOCTORS     (encounter_id; parent_encounter_id = follow-up of)
ENCOUNTERS 1 ── * PRESCRIPTIONS * ── 1 MEDICATIONS
ENCOUNTERS 1 ── * ENCOUNTER_DIAGNOSES * ── 1 DIAGNOSES   (diagnosis_rank 1 = primary)
ENCOUNTERS 1 ── * VITALS                      (in-person types A and B only)
ENCOUNTERS 1 ── 0..1 CLAIMS * ── 1 PATIENT_COVERAGES     (coverage active on the encounter date)
ENCOUNTERS 1 ── * ENCOUNTER_STATUS_HISTORY    (Pending -> Open -> Closed)
DOCTORS * ── * CLINICS through DOCTOR_CLINIC_ASSIGNMENTS (one is_primary per doctor)
```

| Table | Rows | What one row is |
|---|---:|---|
| [PATIENTS](#patients) | 100 | Synthetic patients; one patient may have several encounters. |
| [DOCTORS](#doctors) | 50 | One doctor is assigned to each encounter in this simplified teaching model. |
| [MEDICATIONS](#medications) | 50 | Synthetic catalog for relational practice; no clinical dosing guidance. |
| [ENCOUNTERS](#encounters) | 240 | The main business event. The optional parent ID links an event to a related earlier event. |
| [PRESCRIPTIONS](#prescriptions) | 164 | A prescription links one encounter to one medication; multiple prescriptions may belong to an encounter. |
| [CLINICS](#clinics) | 25 | Primary-care clinics, one per city. |
| [DOCTOR_CLINIC_ASSIGNMENTS](#doctor_clinic_assignments) | 65 | Where doctors practise. Every doctor has one primary clinic; about 30% also cover a second. |
| [PATIENT_DEMOGRAPHICS](#patient_demographics) | 100 | Patient demographics (1:1 with patients). All synthetic. |
| [PATIENT_ADDRESSES](#patient_addresses) | 129 | Postal addresses. Each patient has exactly one primary address (Home); about 30% also have a Mailing address. |
| [INSURANCE_PAYERS](#insurance_payers) | 7 | Insurers. Medicare and Medicaid are government programmes; the rest are fictional plans. |
| [PATIENT_COVERAGES](#patient_coverages) | 95 | Insurance coverage periods. About 8% of patients are uninsured (self-pay). Some switched plan on 2024-07-01, so match coverage to the encounter date. |
| [APPOINTMENTS](#appointments) | 315 | Scheduled visits. Every encounter has exactly one Completed appointment at one of the doctor's clinics; NoShow and Cancelled appointments have no encounter. |
| [DIAGNOSES](#diagnoses) | 20 | Common outpatient diagnoses with ICD-10-CM codes. |
| [ENCOUNTER_DIAGNOSES](#encounter_diagnoses) | 399 | One to three coded diagnoses per encounter; rank 1 is the primary diagnosis. |
| [VITALS](#vitals) | 219 | Vital signs taken at in-person encounters (types A and B). Telehealth (C) has none. |
| [CLAIMS](#claims) | 181 | Insurance claims for Closed encounters of insured patients, using the coverage active on the encounter date. billed_amount = the encounter charge. Paid: allowed = paid + patient_responsibility. Denied: the patient owes the full charge. Submitted: not yet adjudicated. |
| [ENCOUNTER_STATUS_HISTORY](#encounter_status_history) | 672 | Workflow history of encounters: Pending → Open → Closed. The latest row per encounter matches its current status. Closed means documented and coded. |

## PATIENTS

100 rows. Synthetic patients; one patient may have several encounters.

First 5 rows:

| patient_id | patient_name | patient_number | region |
|---|---|---|---|
| 1 | Olivia Bennett | PT-0000001 | North |
| 2 | Liam Shah | PT-0000002 | South |
| 3 | Emma Hughes | PT-0000003 | West |
| 4 | Noah Turner | PT-0000004 | East |
| 5 | Amelia Kim | PT-0000005 | South |

## DOCTORS

50 rows. One doctor is assigned to each encounter in this simplified teaching model.

First 5 rows:

| doctor_id | doctor_name | license_number | specialty |
|---|---|---|---|
| 1 | Dr. Olivia Chen | MD-SIM-000001 | Family Medicine |
| 2 | Dr. Liam Foster | MD-SIM-000002 | Family Medicine |
| 3 | Dr. Emma Davis | MD-SIM-000003 | Family Medicine |
| 4 | Dr. Noah Patel | MD-SIM-000004 | Family Medicine |
| 5 | Dr. Amelia Reed | MD-SIM-000005 | Family Medicine |

## MEDICATIONS

50 rows. Synthetic catalog for relational practice; no clinical dosing guidance.

First 5 rows:

| medication_id | medication_name | medication_code | unit_cost |
|---|---|---|---|
| 1 | Acetaminophen 325mg tablet | MED-00001 | 0.08 |
| 2 | Acetaminophen 500mg tablet | MED-00002 | 0.1 |
| 3 | Ibuprofen 200mg tablet | MED-00003 | 0.1 |
| 4 | Ibuprofen 400mg tablet | MED-00004 | 0.13 |
| 5 | Cetirizine 5mg tablet | MED-00005 | 0.18 |

## ENCOUNTERS

240 rows. The main business event. The optional parent ID links an event to a related earlier event.

First 5 rows:

| encounter_id | patient_id | encounter_reference | encounter_type | status | charge | service_units | encounter_date | started_at | recorded_at | note | backup_note | parent_encounter_id | doctor_id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | HEA-20240101-00001 | A | Closed | 159.0 | 1 | 2024-01-01 | 2024-01-01T11:44:25 | 2024-01-01T11:45:10+00:00 | Routine primary care review | None | None | 1 |
| 2 | 2 | HEA-20240102-00002 | B | Closed | 200.0 | 1 | 2024-01-02 | 2024-01-02T08:05:59 | 2024-01-02T08:07:26+00:00 | Routine primary care review | None | None | 2 |
| 3 | 3 | HEA-20240104-00003 | C | Closed | 104.0 | 1 | 2024-01-04 | 2024-01-04T15:39:40 | 2024-01-04T15:40:06+00:00 | Routine primary care review | None | None | 3 |
| 4 | 4 | HEA-20240105-00004 | C | Closed | 117.0 | 1 | 2024-01-05 | 2024-01-05T13:54:58 | 2024-01-05T13:55:31+00:00 | Routine primary care review | None | None | 4 |
| 5 | 5 | HEA-20240107-00005 | B | Closed | 161.0 | 1 | 2024-01-07 | 2024-01-07T09:51:45 | 2024-01-07T09:52:14+00:00 | Routine primary care review | None | None | 5 |

## PRESCRIPTIONS

164 rows. A prescription links one encounter to one medication; multiple prescriptions may belong to an encounter.

First 5 rows:

| prescription_id | encounter_id | medication_id | prescription_reference | quantity |
|---|---|---|---|---|
| 1 | 1 | 1 | RX-2024-000001 | 60 |
| 2 | 2 | 2 | RX-2024-000002 | 90 |
| 3 | 3 | 3 | RX-2024-000003 | 90 |
| 4 | 4 | 4 | RX-2024-000004 | 60 |
| 5 | 6 | 6 | RX-2024-000006 | 90 |

## CLINICS

25 rows. Primary-care clinics, one per city.

First 5 rows:

| clinic_id | clinic_name | clinic_code | city | state | region | opened_date |
|---|---|---|---|---|---|---|
| 1 | AmeriMed Chicago Family Clinic | CL-001 | Chicago | IL | North | 2016-12-24 |
| 2 | AmeriMed Dallas Family Clinic | CL-002 | Dallas | TX | South | 2016-07-09 |
| 3 | AmeriMed Seattle Family Clinic | CL-003 | Seattle | WA | West | 2010-04-01 |
| 4 | AmeriMed Boston Family Clinic | CL-004 | Boston | MA | East | 2020-04-21 |
| 5 | AmeriMed Atlanta Family Clinic | CL-005 | Atlanta | GA | South | 2015-11-11 |

## DOCTOR_CLINIC_ASSIGNMENTS

65 rows. Where doctors practise. Every doctor has one primary clinic; about 30% also cover a second.

First 5 rows:

| assignment_id | doctor_id | clinic_id | start_date | is_primary |
|---|---|---|---|---|
| 1 | 1 | 12 | 2019-02-26 | True |
| 2 | 2 | 15 | 2013-05-30 | True |
| 3 | 3 | 3 | 2016-04-27 | True |
| 4 | 4 | 4 | 2016-12-16 | True |
| 5 | 5 | 16 | 2014-12-31 | True |

## PATIENT_DEMOGRAPHICS

100 rows. Patient demographics (1:1 with patients). All synthetic.

First 5 rows:

| patient_id | date_of_birth | sex | preferred_language | phone |
|---|---|---|---|---|
| 1 | 1961-09-14 | Male | English | +1-555-1059 |
| 2 | 1981-06-12 | Female | English | +1-555-4206 |
| 3 | 1959-01-31 | Male | English | +1-555-7451 |
| 4 | 1947-05-11 | Female | English | +1-555-6714 |
| 5 | 1951-02-07 | Male | English | +1-555-1769 |

## PATIENT_ADDRESSES

129 rows. Postal addresses. Each patient has exactly one primary address (Home); about 30% also have a Mailing address.

First 5 rows:

| address_id | patient_id | address_type | line1 | line2 | city | state | postal_code | country_code | is_primary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Home | 2887 Franklin Dr | None | Madison | WI | 53742 | US | True |
| 2 | 2 | Home | 1880 Washington Blvd | None | Dallas | TX | 75289 | US | True |
| 3 | 3 | Home | 5230 Meadow Blvd | None | Portland | OR | 97263 | US | True |
| 4 | 4 | Home | 6831 Spring Ct | None | Pittsburgh | PA | 15218 | US | True |
| 5 | 4 | Mailing | 2369 Lake Ln | None | Dallas | TX | 75289 | US | False |

## INSURANCE_PAYERS

7 rows. Insurers. Medicare and Medicaid are government programmes; the rest are fictional plans.

First 5 rows:

| payer_id | payer_name | payer_type |
|---|---|---|
| 1 | Summit Health Plan | Commercial |
| 2 | Blue Heron Health | Commercial |
| 3 | Prairie Care Plan | Commercial |
| 4 | Granite Mutual Health | Commercial |
| 5 | Medicare | Government |

## PATIENT_COVERAGES

95 rows. Insurance coverage periods. About 8% of patients are uninsured (self-pay). Some switched plan on 2024-07-01, so match coverage to the encounter date.

First 5 rows:

| coverage_id | patient_id | payer_id | member_number | start_date | end_date |
|---|---|---|---|---|---|
| 1 | 1 | 1 | M540392117 | 2016-04-16 | None |
| 2 | 3 | 7 | M919203724 | 2020-07-16 | None |
| 3 | 4 | 5 | M122952307 | 2020-07-29 | None |
| 4 | 5 | 7 | M507598943 | 2017-06-18 | None |
| 5 | 6 | 6 | M402227315 | 2018-08-26 | None |

## APPOINTMENTS

315 rows. Scheduled visits. Every encounter has exactly one Completed appointment at one of the doctor's clinics; NoShow and Cancelled appointments have no encounter.

First 5 rows:

| appointment_id | patient_id | doctor_id | clinic_id | scheduled_at | visit_mode | appointment_status | encounter_id |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 12 | 2024-01-01T11:26:25 | InPerson | Completed | 1 |
| 2 | 2 | 2 | 15 | 2024-01-02T07:55:59 | InPerson | Completed | 2 |
| 3 | 3 | 3 | 3 | 2024-01-04T15:20:40 | Telehealth | Completed | 3 |
| 4 | 4 | 4 | 4 | 2024-01-05T13:54:58 | Telehealth | Completed | 4 |
| 5 | 5 | 5 | 16 | 2024-01-07T09:35:45 | InPerson | Completed | 5 |

## DIAGNOSES

20 rows. Common outpatient diagnoses with ICD-10-CM codes.

First 5 rows:

| diagnosis_id | diagnosis_code | description | body_system |
|---|---|---|---|
| 1 | Z00.00 | General adult medical exam | Preventive |
| 2 | I10 | Essential hypertension | Cardiovascular |
| 3 | E11.9 | Type 2 diabetes without complications | Endocrine |
| 4 | E78.5 | Hyperlipidemia, unspecified | Endocrine |
| 5 | J06.9 | Acute upper respiratory infection | Respiratory |

## ENCOUNTER_DIAGNOSES

399 rows. One to three coded diagnoses per encounter; rank 1 is the primary diagnosis.

First 5 rows:

| encounter_diagnosis_id | encounter_id | diagnosis_id | diagnosis_rank |
|---|---|---|---|
| 1 | 1 | 18 | 1 |
| 2 | 2 | 5 | 1 |
| 3 | 2 | 18 | 2 |
| 4 | 3 | 6 | 1 |
| 5 | 4 | 2 | 1 |

## VITALS

219 rows. Vital signs taken at in-person encounters (types A and B). Telehealth (C) has none.

First 5 rows:

| vital_id | encounter_id | recorded_at | systolic_bp | diastolic_bp | heart_rate | temperature_c | weight_kg |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 2024-01-01T11:54:25 | 112 | 74 | 79 | 37.1 | 115.5 |
| 2 | 2 | 2024-01-02T08:08:59 | 128 | 78 | 64 | 36.9 | 68.3 |
| 3 | 5 | 2024-01-07T09:57:45 | 141 | 74 | 84 | 37.2 | 49.5 |
| 4 | 6 | 2024-01-08T13:26:02 | 148 | 87 | 101 | 36.5 | 56.0 |
| 5 | 8 | 2024-01-11T12:56:11 | 154 | 94 | 92 | 36.3 | 109.6 |

## CLAIMS

181 rows. Insurance claims for Closed encounters of insured patients, using the coverage active on the encounter date. billed_amount = the encounter charge. Paid: allowed = paid + patient_responsibility. Denied: the patient owes the full charge. Submitted: not yet adjudicated.

First 5 rows:

| claim_id | encounter_id | coverage_id | claim_number | billed_amount | allowed_amount | paid_amount | patient_responsibility | claim_status | submitted_date | adjudicated_date |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | CLM-0000001 | 159.0 | 93.37 | 68.37 | 25.0 | Paid | 2024-01-02 | 2024-01-30 |
| 2 | 3 | 2 | CLM-0000003 | 104.0 | 67.43 | 37.43 | 30.0 | Paid | 2024-01-06 | 2024-01-27 |
| 3 | 4 | 3 | CLM-0000004 | 117.0 | 98.58 | 73.58 | 25.0 | Paid | 2024-01-06 | 2024-01-13 |
| 4 | 5 | 4 | CLM-0000005 | 161.0 | 119.24 | 79.24 | 40.0 | Paid | 2024-01-08 | 2024-01-15 |
| 5 | 6 | 5 | CLM-0000006 | 137.0 | 86.61 | 86.61 | 0.0 | Paid | 2024-01-13 | 2024-02-08 |

## ENCOUNTER_STATUS_HISTORY

672 rows. Workflow history of encounters: Pending → Open → Closed. The latest row per encounter matches its current status. Closed means documented and coded.

First 5 rows:

| status_history_id | encounter_id | from_status | to_status | changed_at |
|---|---|---|---|---|
| 1 | 1 | None | Pending | 2024-01-01T11:44:25 |
| 2 | 1 | Pending | Open | 2024-01-01T17:10:25 |
| 3 | 1 | Open | Closed | 2024-01-02T07:30:25 |
| 4 | 2 | None | Pending | 2024-01-02T08:05:59 |
| 5 | 2 | Pending | Open | 2024-01-03T07:28:59 |
