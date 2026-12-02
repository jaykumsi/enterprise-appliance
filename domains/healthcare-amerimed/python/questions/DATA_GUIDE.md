# Practice data — amerimed.py

[All topics](README.md)

All questions use the small AmeriMed Healthcare dataset in [amerimed.py](amerimed.py). Copy it next to your answer file and import it with `from amerimed import *`. Some values are `None` or messy on purpose.

## PATIENTS (8 rows)

| patient_id | name | dob | gender | state | region | insurance | phone | email |
|---|---|---|---|---|---|---|---|---|
| 101 | Maria Lopez | 1984-03-12 | F | TX | South | Medicare | 512-555-0101 | maria.lopez@example.com |
| 102 | James Carter | 1959-11-02 | M | NY | North | Aetna | 212-555-0102 | jcarter@example.com |
| 103 | Aisha Khan | 1992-07-25 | F | IL | North | Cigna | 312-555-0103 | aisha.khan@example.com |
| 104 | Robert Chen | 1975-01-30 | M | CA | West | Medicaid | 415-555-0104 | None |
| 105 | Emily Davis | 2001-09-14 | F | TX | South | Aetna | 713-555-0105 | emily.d@example.com |
| 106 | David Wilson | 1948-05-08 | M | FL | South | Medicare | None | dwilson@example.com |
| 107 | Sofia Rossi | 1988-12-19 | F | CA | West | Cigna | 619-555-0107 | sofia.rossi@example.com |
| 108 | Michael Brown | 1966-04-03 | M | NY | North | Self-Pay | 718-555-0108 | mbrown@example.com |

## PROVIDERS (4 rows)

| provider_id | name | specialty | department |
|---|---|---|---|
| 1 | Dr. Priya Nair | Cardiology | Heart Center |
| 2 | Dr. Thomas Reed | Family Medicine | Primary Care |
| 3 | Dr. Laura Kim | Emergency | Emergency |
| 4 | Dr. Samuel Ortiz | Orthopedics | Surgery |

## ENCOUNTERS (10 rows)

| encounter_id | patient_id | provider_id | date | type | status | charge |
|---|---|---|---|---|---|---|
| 1001 | 101 | 2 | 2024-01-05 | Outpatient | Closed | 180.0 |
| 1002 | 102 | 1 | 2024-01-09 | Inpatient | Closed | 5400.0 |
| 1003 | 103 | 3 | 2024-01-15 | Emergency | Closed | 1250.5 |
| 1004 | 101 | 1 | 2024-02-02 | Outpatient | Closed | 320.0 |
| 1005 | 104 | 4 | 2024-02-11 | Inpatient | Open | 8900.0 |
| 1006 | 105 | 2 | 2024-02-20 | Outpatient | Closed | 150.0 |
| 1007 | 106 | 1 | 2024-03-01 | Emergency | Closed | 2100.0 |
| 1008 | 107 | 2 | 2024-03-07 | Outpatient | Open | 210.0 |
| 1009 | 102 | 3 | 2024-03-18 | Emergency | Closed | 980.0 |
| 1010 | 103 | 2 | 2024-03-25 | Outpatient | Open | None |

## CLAIMS (8 rows)

| claim_id | encounter_id | payer | billed | paid | status |
|---|---|---|---|---|---|
| C-5001 | 1001 | Medicare | 180.0 | 144.0 | Paid |
| C-5002 | 1002 | Aetna | 5400.0 | 4860.0 | Paid |
| C-5003 | 1003 | Cigna | 1250.5 | 0.0 | Denied |
| C-5004 | 1004 | Medicare | 320.0 | 256.0 | Paid |
| C-5005 | 1005 | Medicaid | 8900.0 | 0.0 | Pending |
| C-5006 | 1006 | Aetna | 150.0 | 120.0 | Paid |
| C-5007 | 1007 | Medicare | 2100.0 | 1680.0 | Paid |
| C-5008 | 1009 | Aetna | 980.0 | 0.0 | Denied |

## PRESCRIPTIONS (7 rows)

| rx_id | patient_id | drug | dose_mg | days |
|---|---|---|---|---|
| 9001 | 101 | Metformin | 500 | 90 |
| 9002 | 102 | Atorvastatin | 20 | 30 |
| 9003 | 102 | Lisinopril | 10 | 30 |
| 9004 | 104 | Ibuprofen | 400 | 10 |
| 9005 | 106 | Warfarin | 5 | 60 |
| 9006 | 107 | Amoxicillin | 500 | 7 |
| 9007 | 101 | Lisinopril | 10 | 90 |

## VITALS (8 rows)

| patient_id | date | systolic | diastolic | heart_rate | temp_f |
|---|---|---|---|---|---|
| 101 | 2024-01-05 | 128 | 82 | 72 | 98.6 |
| 102 | 2024-01-09 | 152 | 95 | 88 | 99.1 |
| 103 | 2024-01-15 | 118 | 76 | 104 | 101.3 |
| 101 | 2024-02-02 | 135 | 85 | 70 | 98.4 |
| 104 | 2024-02-11 | 141 | 90 | 79 | 98.9 |
| 105 | 2024-02-20 | 110 | 70 | None | 98.2 |
| 106 | 2024-03-01 | 165 | 100 | 96 | 99.8 |
| 107 | 2024-03-07 | 122 | 80 | 66 | 98.7 |

## INTAKE_LINES

```text
  101 | maria lopez | 1984-03-12 | TX  
102|JAMES CARTER|1959-11-02|ny
103 | Aisha Khan | 1992-07-25 | IL
bad line without separators
104 | Robert Chen | 1975-01-30 | ca
```

## ICD10_CODES

| code | description |
|---|---|
| E11.9 | Type 2 diabetes |
| I10 | Hypertension |
| J45.909 | Asthma |
| M54.5 | Low back pain |
| R50.9 | Fever |
| S52.501A | Wrist fracture |

## DIAGNOSES

List of `(encounter_id, icd10_code)` tuples: `(1001, 'E11.9')`, `(1002, 'I10')`, `(1003, 'R50.9')`, `(1004, 'I10')`, `(1004, 'E11.9')`, `(1005, 'S52.501A')`, `(1006, 'J45.909')`, `(1007, 'I10')`, `(1008, 'M54.5')`, `(1009, 'R50.9')`
