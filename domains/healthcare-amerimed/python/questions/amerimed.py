"""AmeriMed Healthcare practice data for the Python assignments.

Copy this file next to your answer files and use:  from amerimed import *
The data is small on purpose so you can check results by hand. Some values are
missing (None) or messy on purpose; questions tell you when to handle them.
"""

HOSPITAL = "AmeriMed Healthcare"

PATIENTS = [
    {"patient_id": 101, "name": "Maria Lopez",    "dob": "1984-03-12", "gender": "F", "state": "TX", "region": "South", "insurance": "Medicare", "phone": "512-555-0101", "email": "maria.lopez@example.com"},
    {"patient_id": 102, "name": "James Carter",   "dob": "1959-11-02", "gender": "M", "state": "NY", "region": "North", "insurance": "Aetna",    "phone": "212-555-0102", "email": "jcarter@example.com"},
    {"patient_id": 103, "name": "Aisha Khan",     "dob": "1992-07-25", "gender": "F", "state": "IL", "region": "North", "insurance": "Cigna",    "phone": "312-555-0103", "email": "aisha.khan@example.com"},
    {"patient_id": 104, "name": "Robert Chen",    "dob": "1975-01-30", "gender": "M", "state": "CA", "region": "West",  "insurance": "Medicaid", "phone": "415-555-0104", "email": None},
    {"patient_id": 105, "name": "Emily Davis",    "dob": "2001-09-14", "gender": "F", "state": "TX", "region": "South", "insurance": "Aetna",    "phone": "713-555-0105", "email": "emily.d@example.com"},
    {"patient_id": 106, "name": "David Wilson",   "dob": "1948-05-08", "gender": "M", "state": "FL", "region": "South", "insurance": "Medicare", "phone": None,            "email": "dwilson@example.com"},
    {"patient_id": 107, "name": "Sofia Rossi",    "dob": "1988-12-19", "gender": "F", "state": "CA", "region": "West",  "insurance": "Cigna",    "phone": "619-555-0107", "email": "sofia.rossi@example.com"},
    {"patient_id": 108, "name": "Michael Brown",  "dob": "1966-04-03", "gender": "M", "state": "NY", "region": "North", "insurance": "Self-Pay", "phone": "718-555-0108", "email": "mbrown@example.com"},
]

PROVIDERS = [
    {"provider_id": 1, "name": "Dr. Priya Nair",    "specialty": "Cardiology",       "department": "Heart Center"},
    {"provider_id": 2, "name": "Dr. Thomas Reed",   "specialty": "Family Medicine",  "department": "Primary Care"},
    {"provider_id": 3, "name": "Dr. Laura Kim",     "specialty": "Emergency",        "department": "Emergency"},
    {"provider_id": 4, "name": "Dr. Samuel Ortiz",  "specialty": "Orthopedics",      "department": "Surgery"},
]

# Patient 108 has no encounters. Encounter 1010 has no charge recorded yet.
ENCOUNTERS = [
    {"encounter_id": 1001, "patient_id": 101, "provider_id": 2, "date": "2024-01-05", "type": "Outpatient", "status": "Closed", "charge": 180.00},
    {"encounter_id": 1002, "patient_id": 102, "provider_id": 1, "date": "2024-01-09", "type": "Inpatient",  "status": "Closed", "charge": 5400.00},
    {"encounter_id": 1003, "patient_id": 103, "provider_id": 3, "date": "2024-01-15", "type": "Emergency",  "status": "Closed", "charge": 1250.50},
    {"encounter_id": 1004, "patient_id": 101, "provider_id": 1, "date": "2024-02-02", "type": "Outpatient", "status": "Closed", "charge": 320.00},
    {"encounter_id": 1005, "patient_id": 104, "provider_id": 4, "date": "2024-02-11", "type": "Inpatient",  "status": "Open",   "charge": 8900.00},
    {"encounter_id": 1006, "patient_id": 105, "provider_id": 2, "date": "2024-02-20", "type": "Outpatient", "status": "Closed", "charge": 150.00},
    {"encounter_id": 1007, "patient_id": 106, "provider_id": 1, "date": "2024-03-01", "type": "Emergency",  "status": "Closed", "charge": 2100.00},
    {"encounter_id": 1008, "patient_id": 107, "provider_id": 2, "date": "2024-03-07", "type": "Outpatient", "status": "Open",   "charge": 210.00},
    {"encounter_id": 1009, "patient_id": 102, "provider_id": 3, "date": "2024-03-18", "type": "Emergency",  "status": "Closed", "charge": 980.00},
    {"encounter_id": 1010, "patient_id": 103, "provider_id": 2, "date": "2024-03-25", "type": "Outpatient", "status": "Open",   "charge": None},
]

CLAIMS = [
    {"claim_id": "C-5001", "encounter_id": 1001, "payer": "Medicare", "billed": 180.00,  "paid": 144.00,  "status": "Paid"},
    {"claim_id": "C-5002", "encounter_id": 1002, "payer": "Aetna",    "billed": 5400.00, "paid": 4860.00, "status": "Paid"},
    {"claim_id": "C-5003", "encounter_id": 1003, "payer": "Cigna",    "billed": 1250.50, "paid": 0.00,    "status": "Denied"},
    {"claim_id": "C-5004", "encounter_id": 1004, "payer": "Medicare", "billed": 320.00,  "paid": 256.00,  "status": "Paid"},
    {"claim_id": "C-5005", "encounter_id": 1005, "payer": "Medicaid", "billed": 8900.00, "paid": 0.00,    "status": "Pending"},
    {"claim_id": "C-5006", "encounter_id": 1006, "payer": "Aetna",    "billed": 150.00,  "paid": 120.00,  "status": "Paid"},
    {"claim_id": "C-5007", "encounter_id": 1007, "payer": "Medicare", "billed": 2100.00, "paid": 1680.00, "status": "Paid"},
    {"claim_id": "C-5008", "encounter_id": 1009, "payer": "Aetna",    "billed": 980.00,  "paid": 0.00,    "status": "Denied"},
]

PRESCRIPTIONS = [
    {"rx_id": 9001, "patient_id": 101, "drug": "Metformin",    "dose_mg": 500, "days": 90},
    {"rx_id": 9002, "patient_id": 102, "drug": "Atorvastatin", "dose_mg": 20,  "days": 30},
    {"rx_id": 9003, "patient_id": 102, "drug": "Lisinopril",   "dose_mg": 10,  "days": 30},
    {"rx_id": 9004, "patient_id": 104, "drug": "Ibuprofen",    "dose_mg": 400, "days": 10},
    {"rx_id": 9005, "patient_id": 106, "drug": "Warfarin",     "dose_mg": 5,   "days": 60},
    {"rx_id": 9006, "patient_id": 107, "drug": "Amoxicillin",  "dose_mg": 500, "days": 7},
    {"rx_id": 9007, "patient_id": 101, "drug": "Lisinopril",   "dose_mg": 10,  "days": 90},
]

# One reading per visit. Patient 105 has a missing heart rate.
VITALS = [
    {"patient_id": 101, "date": "2024-01-05", "systolic": 128, "diastolic": 82, "heart_rate": 72,   "temp_f": 98.6},
    {"patient_id": 102, "date": "2024-01-09", "systolic": 152, "diastolic": 95, "heart_rate": 88,   "temp_f": 99.1},
    {"patient_id": 103, "date": "2024-01-15", "systolic": 118, "diastolic": 76, "heart_rate": 104,  "temp_f": 101.3},
    {"patient_id": 101, "date": "2024-02-02", "systolic": 135, "diastolic": 85, "heart_rate": 70,   "temp_f": 98.4},
    {"patient_id": 104, "date": "2024-02-11", "systolic": 141, "diastolic": 90, "heart_rate": 79,   "temp_f": 98.9},
    {"patient_id": 105, "date": "2024-02-20", "systolic": 110, "diastolic": 70, "heart_rate": None, "temp_f": 98.2},
    {"patient_id": 106, "date": "2024-03-01", "systolic": 165, "diastolic": 100, "heart_rate": 96,  "temp_f": 99.8},
    {"patient_id": 107, "date": "2024-03-07", "systolic": 122, "diastolic": 80, "heart_rate": 66,   "temp_f": 98.7},
]

# Raw text lines as they might arrive from an intake kiosk (messy on purpose).
INTAKE_LINES = [
    "  101 | maria lopez | 1984-03-12 | TX  ",
    "102|JAMES CARTER|1959-11-02|ny",
    "103 | Aisha Khan | 1992-07-25 | IL",
    "bad line without separators",
    "104 | Robert Chen | 1975-01-30 | ca",
]

ICD10_CODES = {"E11.9": "Type 2 diabetes", "I10": "Hypertension", "J45.909": "Asthma",
               "M54.5": "Low back pain", "R50.9": "Fever", "S52.501A": "Wrist fracture"}

DIAGNOSES = [  # (encounter_id, icd10_code)
    (1001, "E11.9"), (1002, "I10"), (1003, "R50.9"), (1004, "I10"), (1004, "E11.9"),
    (1005, "S52.501A"), (1006, "J45.909"), (1007, "I10"), (1008, "M54.5"), (1009, "R50.9"),
]
