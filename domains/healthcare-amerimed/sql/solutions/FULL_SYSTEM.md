# AmeriMed Healthcare: full source system — instructor solutions

[Student questions](../questions/FULL_SYSTEM.md) · [Instructor index](README.md)

Every reference answer below was run against the full data (sql/full/), and the result shown is the real one: the row count and the first rows. Any answer with the same rows is correct; column names and row order only matter where the question asks for them.

## Beginner

### HEALTHCARE-FULL-B01: Clinic directory

*Reference data*

List every clinic with `ClinicCode`, `ClinicName`, `City`, `State` and `Region`, ordered by `Region` and then `ClinicName`.

**Reference answer**

```sql
SELECT ClinicCode, ClinicName, City, State, Region
FROM healthcare.Clinics
ORDER BY Region, ClinicName;
```

**Result on the full data:** 25 rows; the first 5:

| ClinicCode | ClinicName | City | State | Region |
|---|---|---|---|---|
| CL-024 | AmeriMed Baltimore Family Clinic | Baltimore | MD | East |
| CL-004 | AmeriMed Boston Family Clinic | Boston | MA | East |
| CL-025 | AmeriMed Pittsburgh Family Clinic | Pittsburgh | PA | East |
| CL-022 | AmeriMed Richmond Family Clinic | Richmond | VA | East |
| CL-001 | AmeriMed Chicago Family Clinic | Chicago | IL | North |

### HEALTHCARE-FULL-B02: Clinics per region

*Reference data*

How many clinics are there in each region? Return `Region` and `Clinics`, largest first.

**Reference answer**

```sql
SELECT Region, COUNT(*) AS Clinics
FROM healthcare.Clinics
GROUP BY Region
ORDER BY Clinics DESC, Region;
```

**Result on the full data:** 4 rows:

| Region | Clinics |
|---|---|
| South | 9 |
| North | 6 |
| West | 6 |
| East | 4 |

### HEALTHCARE-FULL-B03: Payers by type

*Reference data*

Count the insurance payers by `PayerType` (Commercial or Government) and list their names in one comma-separated column, alphabetically.

**Reference answer**

```sql
SELECT PayerType, COUNT(*) AS Payers,
       STRING_AGG(PayerName, ', ') WITHIN GROUP (ORDER BY PayerName) AS PayerNames
FROM healthcare.InsurancePayers
GROUP BY PayerType
ORDER BY PayerType;
```

**Result on the full data:** 2 rows:

| PayerType | Payers | PayerNames |
|---|---|---|
| Commercial | 5 | Blue Heron Health, Granite Mutual Health, Lakeview Medicare Advantage, Prairie Care Plan, Summit Health Plan |
| Government | 2 | Medicaid, Medicare |

### HEALTHCARE-FULL-B04: Diagnosis catalog by body system

*Reference data*

Count the diagnoses in the catalog per `BodySystem`. Order by the count (largest first), then the body system.

**Reference answer**

```sql
SELECT BodySystem, COUNT(*) AS Diagnoses
FROM healthcare.Diagnoses
GROUP BY BodySystem
ORDER BY Diagnoses DESC, BodySystem;
```

**Result on the full data:** 11 rows; the first 5:

| BodySystem | Diagnoses |
|---|---|
| Endocrine | 4 |
| Respiratory | 3 |
| Mental Health | 2 |
| Musculoskeletal | 2 |
| Neurological | 2 |

### HEALTHCARE-FULL-B05: Patients born before 1960

*One-to-one details*

`PatientDemographics` has one row per patient (its key is `PatientID`). List `PatientNumber`, `PatientName`, `DateOfBirth` and `Sex` of the patients born before 1960-01-01, oldest first.

**Reference answer**

```sql
SELECT p.PatientNumber, p.PatientName, d.DateOfBirth, d.Sex
FROM healthcare.Patients p
JOIN healthcare.PatientDemographics d ON d.PatientID = p.PatientID
WHERE d.DateOfBirth < CAST('1960-01-01' AS date)
ORDER BY d.DateOfBirth;
```

**Result on the full data:** 33 rows; the first 5:

| PatientNumber | PatientName | DateOfBirth | Sex |
|---|---|---|---|
| PT-0000059 | Chloe Shah | 1939-01-04 | Female |
| PT-0000040 | Lucas Walker | 1940-10-20 | Male |
| PT-0000068 | James Turner | 1941-11-20 | Female |
| PT-0000085 | Scarlett Lewis | 1942-01-26 | Female |
| PT-0000096 | Elijah Wilson | 1942-04-01 | Male |

**Teaching note:** A one-to-one join never multiplies rows: check that the count matches the filter on PatientDemographics alone.

### HEALTHCARE-FULL-B06: Primary address of every patient

*Addresses*

Every patient has exactly one primary address (`IsPrimary = 1`). Return `PatientNumber`, `City`, `State` and `PostalCode` of each patient's primary address, ordered by `PatientNumber`. How many rows do you get?

**Reference answer**

```sql
SELECT p.PatientNumber, a.City, a.State, a.PostalCode
FROM healthcare.Patients p
JOIN healthcare.PatientAddresses a ON a.PatientID = p.PatientID AND a.IsPrimary = 1
ORDER BY p.PatientNumber;
```

**Result on the full data:** 100 rows; the first 5:

| PatientNumber | City | State | PostalCode |
|---|---|---|---|
| PT-0000001 | Madison | WI | 53742 |
| PT-0000002 | Dallas | TX | 75289 |
| PT-0000003 | Portland | OR | 97263 |
| PT-0000004 | Pittsburgh | PA | 15218 |
| PT-0000005 | Tampa | FL | 33659 |

**Teaching note:** 100 rows, one per patient. Putting the IsPrimary filter in the ON clause or the WHERE clause gives the same result for an inner join; discuss why it matters for a LEFT JOIN.

### HEALTHCARE-FULL-B07: Patients with a mailing address

*Addresses*

Which patients also have a `Mailing` address? Return `PatientNumber`, `PatientName` and the mailing `City`, ordered by `PatientNumber`.

**Reference answer**

```sql
SELECT p.PatientNumber, p.PatientName, a.City AS MailingCity
FROM healthcare.Patients p
JOIN healthcare.PatientAddresses a ON a.PatientID = p.PatientID
WHERE a.AddressType = 'Mailing'
ORDER BY p.PatientNumber;
```

**Result on the full data:** 29 rows; the first 5:

| PatientNumber | PatientName | MailingCity |
|---|---|---|
| PT-0000004 | Noah Turner | Dallas |
| PT-0000008 | James Walker | Raleigh |
| PT-0000011 | Isabella Robinson | Tulsa |
| PT-0000015 | Evelyn Clark | Detroit |
| PT-0000019 | Sofia Patel | Sacramento |

### HEALTHCARE-FULL-B08: Appointment outcomes

*Appointments*

Count the appointments per `AppointmentStatus` and show each status as a percentage of all appointments (one decimal).

**Reference answer**

```sql
SELECT AppointmentStatus, COUNT(*) AS Appointments,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS decimal(5,1)) AS PctOfAll
FROM healthcare.Appointments
GROUP BY AppointmentStatus
ORDER BY Appointments DESC;
```

**Result on the full data:** 3 rows:

| AppointmentStatus | Appointments | PctOfAll |
|---|---|---|
| Completed | 240 | 76.2 |
| NoShow | 40 | 12.7 |
| Cancelled | 35 | 11.1 |

**Teaching note:** SUM(COUNT(*)) OVER () is the grand total next to each group: a window over the grouped result.

### HEALTHCARE-FULL-B09: Visit mode by outcome

*Appointments*

Show one row per `VisitMode` (InPerson, Telehealth) with three columns: how many appointments were `Completed`, `NoShow` and `Cancelled`.

**Reference answer**

```sql
SELECT VisitMode,
       SUM(CASE WHEN AppointmentStatus = 'Completed' THEN 1 ELSE 0 END) AS Completed,
       SUM(CASE WHEN AppointmentStatus = 'NoShow' THEN 1 ELSE 0 END) AS NoShow,
       SUM(CASE WHEN AppointmentStatus = 'Cancelled' THEN 1 ELSE 0 END) AS Cancelled
FROM healthcare.Appointments
GROUP BY VisitMode
ORDER BY VisitMode;
```

**Result on the full data:** 2 rows:

| VisitMode | Completed | NoShow | Cancelled |
|---|---|---|---|
| InPerson | 219 | 31 | 25 |
| Telehealth | 21 | 9 | 10 |

### HEALTHCARE-FULL-B10: Claims by status

*Claims*

For each `ClaimStatus` return the number of claims, the total `BilledAmount` and the total `PaidAmount`. What do you see for `Submitted` claims, and why?

**Reference answer**

```sql
SELECT ClaimStatus, COUNT(*) AS Claims, SUM(BilledAmount) AS Billed, SUM(PaidAmount) AS Paid
FROM healthcare.Claims
GROUP BY ClaimStatus
ORDER BY ClaimStatus;
```

**Result on the full data:** 3 rows:

| ClaimStatus | Claims | Billed | Paid |
|---|---|---|---|
| Denied | 7 | 1237 | 0 |
| Paid | 159 | 24484 | 13096.50 |
| Submitted | 15 | 2344 | NULL |

**Teaching note:** Submitted claims are not adjudicated yet, so PaidAmount is NULL and SUM returns NULL, not 0. Denied claims have PaidAmount 0: a real zero.

### HEALTHCARE-FULL-B11: Vital sign ranges

*Vital signs*

From `Vitals`, return the number of readings, the average systolic and diastolic blood pressure (one decimal) and the lowest and highest heart rate.

**Reference answer**

```sql
SELECT COUNT(*) AS Readings,
       CAST(AVG(1.0 * SystolicBp) AS decimal(5,1)) AS AvgSystolic,
       CAST(AVG(1.0 * DiastolicBp) AS decimal(5,1)) AS AvgDiastolic,
       MIN(HeartRate) AS MinHeartRate, MAX(HeartRate) AS MaxHeartRate
FROM healthcare.Vitals;
```

**Result on the full data:** 1 row:

| Readings | AvgSystolic | AvgDiastolic | MinHeartRate | MaxHeartRate |
|---|---|---|---|---|
| 219 | 130.6 | 76.2 | 56 | 102 |

**Teaching note:** AVG of an int column is an int in SQL Server: multiply by 1.0 first.

### HEALTHCARE-FULL-B12: Medication spend

*Prescriptions*

Which medications cost the most? For each prescribed medication return `MedicationCode`, `MedicationName`, the number of prescriptions, the total `Quantity` and the cost `SUM(Quantity * UnitCost)`. Show the ten highest costs.

**Reference answer**

```sql
SELECT m.MedicationCode, m.MedicationName, COUNT(*) AS Prescriptions, SUM(p.Quantity) AS TotalQuantity,
       SUM(p.Quantity * m.UnitCost) AS Cost
FROM healthcare.Prescriptions p
JOIN healthcare.Medications m ON m.MedicationID = p.MedicationID
GROUP BY m.MedicationCode, m.MedicationName
ORDER BY Cost DESC, m.MedicationName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| MedicationCode | MedicationName | Prescriptions | TotalQuantity | Cost |
|---|---|---|---|---|
| MED-00009 | Omeprazole 10mg tablet | 5 | 360 | 86.40 |
| MED-00006 | Cetirizine 10mg tablet | 5 | 360 | 82.80 |
| MED-00012 | Famotidine 20mg tablet | 5 | 300 | 78 |
| MED-00008 | Loratadine 10mg tablet | 5 | 360 | 75.60 |
| MED-00034 | Levothyroxine 50mcg tablet | 4 | 300 | 75 |

### HEALTHCARE-FULL-B13: Current coverages per payer

*Coverage periods*

A coverage with no `EndDate` is still active. Count the active coverages per payer: `PayerName`, `PayerType`, `ActiveCoverages`, largest first.

**Reference answer**

```sql
SELECT p.PayerName, p.PayerType, COUNT(*) AS ActiveCoverages
FROM healthcare.PatientCoverages c
JOIN healthcare.InsurancePayers p ON p.PayerID = c.PayerID
WHERE c.EndDate IS NULL
GROUP BY p.PayerName, p.PayerType
ORDER BY ActiveCoverages DESC, p.PayerName;
```

**Result on the full data:** 7 rows; the first 5:

| PayerName | PayerType | ActiveCoverages |
|---|---|---|
| Summit Health Plan | Commercial | 21 |
| Blue Heron Health | Commercial | 15 |
| Lakeview Medicare Advantage | Commercial | 14 |
| Medicare | Government | 14 |
| Prairie Care Plan | Commercial | 11 |

### HEALTHCARE-FULL-B14: Each doctor's primary clinic

*Doctors and clinics*

Every doctor has one primary clinic (`DoctorClinicAssignments.IsPrimary = 1`). List `DoctorName`, `ClinicName` and `City`, ordered by `DoctorName`.

**Reference answer**

```sql
SELECT d.DoctorName, c.ClinicName, c.City
FROM healthcare.DoctorClinicAssignments a
JOIN healthcare.Doctors d ON d.DoctorID = a.DoctorID
JOIN healthcare.Clinics c ON c.ClinicID = a.ClinicID
WHERE a.IsPrimary = 1
ORDER BY d.DoctorName;
```

**Result on the full data:** 50 rows; the first 5:

| DoctorName | ClinicName | City |
|---|---|---|
| Dr. Alexander Garcia | AmeriMed Tulsa Family Clinic | Tulsa |
| Dr. Alexander Walker | AmeriMed Boston Family Clinic | Boston |
| Dr. Amelia Davis | AmeriMed Tampa Family Clinic | Tampa |
| Dr. Amelia Reed | AmeriMed Raleigh Family Clinic | Raleigh |
| Dr. Avery Robinson | AmeriMed Chicago Family Clinic | Chicago |

### HEALTHCARE-FULL-B15: Most common primary diagnoses

*Diagnoses*

Rank 1 in `EncounterDiagnoses` is the primary diagnosis of an encounter. Count the encounters per primary diagnosis: `DiagnosisCode`, `Description`, `Encounters`, most frequent first.

**Reference answer**

```sql
SELECT d.DiagnosisCode, d.Description, COUNT(*) AS Encounters
FROM healthcare.EncounterDiagnoses ed
JOIN healthcare.Diagnoses d ON d.DiagnosisID = ed.DiagnosisID
WHERE ed.DiagnosisRank = 1
GROUP BY d.DiagnosisCode, d.Description
ORDER BY Encounters DESC, d.DiagnosisCode;
```

**Result on the full data:** 20 rows; the first 5:

| DiagnosisCode | Description | Encounters |
|---|---|---|
| G47.00 | Insomnia, unspecified | 19 |
| F41.1 | Generalized anxiety disorder | 16 |
| K21.9 | Gastro-esophageal reflux disease | 16 |
| R51.9 | Headache, unspecified | 14 |
| Z23 | Encounter for immunization | 14 |

## Intermediate

### HEALTHCARE-FULL-I01: Self-pay patients

*Coverage periods*

Which patients have never had insurance coverage (no row in `PatientCoverages`)? Use `NOT EXISTS`. Return `PatientNumber` and `PatientName`.

**Reference answer**

```sql
SELECT p.PatientNumber, p.PatientName
FROM healthcare.Patients p
WHERE NOT EXISTS (SELECT 1 FROM healthcare.PatientCoverages c WHERE c.PatientID = p.PatientID)
ORDER BY p.PatientNumber;
```

**Result on the full data:** 10 rows; the first 5:

| PatientNumber | PatientName |
|---|---|
| PT-0000002 | Liam Shah |
| PT-0000009 | Charlotte Brooks |
| PT-0000013 | Mia Nguyen |
| PT-0000031 | Olivia Singh |
| PT-0000039 | Charlotte Parker |

### HEALTHCARE-FULL-I02: Age bands on 2024-12-31

*One-to-one details*

Compute each patient's age in whole years on 2024-12-31 (a birthday later in the year has not happened yet) and count the patients per band: `0-17`, `18-39`, `40-64`, `65+`.

**Reference answer**

```sql
WITH ages AS (
    SELECT PatientID,
           DATEDIFF(year, DateOfBirth, CAST('2024-12-31' AS date))
           - CASE WHEN DATEADD(year, DATEDIFF(year, DateOfBirth, CAST('2024-12-31' AS date)), DateOfBirth)
                       > CAST('2024-12-31' AS date) THEN 1 ELSE 0 END AS Age
    FROM healthcare.PatientDemographics
)
SELECT CASE WHEN Age < 18 THEN '0-17' WHEN Age < 40 THEN '18-39' WHEN Age < 65 THEN '40-64' ELSE '65+' END AS AgeBand,
       COUNT(*) AS Patients
FROM ages
GROUP BY CASE WHEN Age < 18 THEN '0-17' WHEN Age < 40 THEN '18-39' WHEN Age < 65 THEN '40-64' ELSE '65+' END
ORDER BY AgeBand;
```

**Result on the full data:** 4 rows:

| AgeBand | Patients |
|---|---|
| 0-17 | 2 |
| 18-39 | 32 |
| 40-64 | 33 |
| 65+ | 33 |

**Teaching note:** DATEDIFF(year, ...) counts year boundaries, not birthdays: subtract one when the birthday falls after the reference date.

### HEALTHCARE-FULL-I03: No-show rate per clinic

*Appointments*

For each clinic with at least 10 appointments, return `ClinicName`, the number of appointments, the number of no-shows and the no-show rate in percent (one decimal). Highest rate first.

**Reference answer**

```sql
SELECT c.ClinicName, COUNT(*) AS Appointments,
       SUM(CASE WHEN a.AppointmentStatus = 'NoShow' THEN 1 ELSE 0 END) AS NoShows,
       CAST(100.0 * SUM(CASE WHEN a.AppointmentStatus = 'NoShow' THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,1))
           AS NoShowRatePct
FROM healthcare.Appointments a
JOIN healthcare.Clinics c ON c.ClinicID = a.ClinicID
GROUP BY c.ClinicName
HAVING COUNT(*) >= 10
ORDER BY NoShowRatePct DESC, c.ClinicName;
```

**Result on the full data:** 16 rows; the first 5:

| ClinicName | Appointments | NoShows | NoShowRatePct |
|---|---|---|---|
| AmeriMed Boston Family Clinic | 14 | 4 | 28.6 |
| AmeriMed Columbus Family Clinic | 13 | 3 | 23.1 |
| AmeriMed Raleigh Family Clinic | 26 | 6 | 23.1 |
| AmeriMed Omaha Family Clinic | 23 | 5 | 21.7 |
| AmeriMed Seattle Family Clinic | 16 | 3 | 18.8 |

### HEALTHCARE-FULL-I04: Doctors who cover two clinics

*Doctors and clinics*

Which doctors work at more than one clinic? Return `DoctorName`, the number of clinics, and the clinic names in one column with the primary clinic first.

**Reference answer**

```sql
SELECT d.DoctorName, COUNT(*) AS Clinics,
       STRING_AGG(c.ClinicName, ' | ') WITHIN GROUP (ORDER BY CASE WHEN a.IsPrimary = 1 THEN 0 ELSE 1 END, c.ClinicName)
           AS ClinicNames
FROM healthcare.DoctorClinicAssignments a
JOIN healthcare.Doctors d ON d.DoctorID = a.DoctorID
JOIN healthcare.Clinics c ON c.ClinicID = a.ClinicID
GROUP BY d.DoctorName
HAVING COUNT(*) > 1
ORDER BY d.DoctorName;
```

**Result on the full data:** 15 rows; the first 5:

| DoctorName | Clinics | ClinicNames |
|---|---|---|
| Dr. Avery Robinson | 2 | AmeriMed Chicago Family Clinic \| AmeriMed Wichita Family Clinic |
| Dr. Benjamin Walker | 2 | AmeriMed Phoenix Family Clinic \| AmeriMed Boise Family Clinic |
| Dr. Charlotte Martinez | 2 | AmeriMed Austin Family Clinic \| AmeriMed Miami Family Clinic |
| Dr. Chloe Patel | 2 | AmeriMed Pittsburgh Family Clinic \| AmeriMed Baltimore Family Clinic |
| Dr. Daniel Rivera | 2 | AmeriMed Richmond Family Clinic \| AmeriMed Pittsburgh Family Clinic |

### HEALTHCARE-FULL-I05: Where encounters happen

*Appointments*

An encounter takes place at the clinic of its `Completed` appointment. Count the encounters per clinic `Region` and give the total charge. Check that the counts add up to the number of encounters.

**Reference answer**

```sql
SELECT c.Region, COUNT(*) AS Encounters, SUM(e.Charge) AS TotalCharge
FROM healthcare.Encounters e
JOIN healthcare.Appointments a ON a.EncounterID = e.EncounterID AND a.AppointmentStatus = 'Completed'
JOIN healthcare.Clinics c ON c.ClinicID = a.ClinicID
GROUP BY c.Region
ORDER BY c.Region;
```

**Result on the full data:** 4 rows:

| Region | Encounters | TotalCharge |
|---|---|---|
| East | 34 | 5508 |
| North | 58 | 8763 |
| South | 90 | 13745 |
| West | 58 | 8647 |

**Teaching note:** The counts add up to 240, all encounters: each one has exactly one Completed appointment.

### HEALTHCARE-FULL-I06: Collection rate per payer

*Claims*

For `Paid` claims, return per payer: `PayerName`, the number of claims, total billed, total paid and the collection rate (paid / billed, in percent, one decimal). Claims reach the payer through the coverage. Lowest rate first.

**Reference answer**

```sql
SELECT p.PayerName, COUNT(*) AS Claims, SUM(cl.BilledAmount) AS Billed, SUM(cl.PaidAmount) AS Paid,
       CAST(100.0 * SUM(cl.PaidAmount) / SUM(cl.BilledAmount) AS decimal(5,1)) AS CollectionRatePct
FROM healthcare.Claims cl
JOIN healthcare.PatientCoverages c ON c.CoverageID = cl.CoverageID
JOIN healthcare.InsurancePayers p ON p.PayerID = c.PayerID
WHERE cl.ClaimStatus = 'Paid'
GROUP BY p.PayerName
ORDER BY CollectionRatePct, p.PayerName;
```

**Result on the full data:** 7 rows; the first 5:

| PayerName | Claims | Billed | Paid | CollectionRatePct |
|---|---|---|---|---|
| Blue Heron Health | 28 | 4530 | 2292.45 | 50.6 |
| Prairie Care Plan | 17 | 2619 | 1330.94 | 50.8 |
| Granite Mutual Health | 15 | 2288 | 1171.98 | 51.2 |
| Medicare | 24 | 3482 | 1807.82 | 51.9 |
| Lakeview Medicare Advantage | 23 | 3861 | 2028.60 | 52.5 |

### HEALTHCARE-FULL-I07: Denial rate by payer type

*Claims*

Among adjudicated claims (`Paid` or `Denied`), what share was denied for Commercial and for Government payers? Return `PayerType`, adjudicated claims, denied claims and the denial rate in percent.

**Reference answer**

```sql
SELECT p.PayerType, COUNT(*) AS Adjudicated,
       SUM(CASE WHEN cl.ClaimStatus = 'Denied' THEN 1 ELSE 0 END) AS Denied,
       CAST(100.0 * SUM(CASE WHEN cl.ClaimStatus = 'Denied' THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,1)) AS DenialRatePct
FROM healthcare.Claims cl
JOIN healthcare.PatientCoverages c ON c.CoverageID = cl.CoverageID
JOIN healthcare.InsurancePayers p ON p.PayerID = c.PayerID
WHERE cl.ClaimStatus IN ('Paid', 'Denied')
GROUP BY p.PayerType
ORDER BY p.PayerType;
```

**Result on the full data:** 2 rows:

| PayerType | Adjudicated | Denied | DenialRatePct |
|---|---|---|---|
| Commercial | 123 | 5 | 4.1 |
| Government | 43 | 2 | 4.7 |

**Teaching note:** Leave Submitted claims out of the denominator: they have no outcome yet.

### HEALTHCARE-FULL-I08: Days to adjudicate

*Claims*

For adjudicated claims, compute the days from `SubmittedDate` to `AdjudicatedDate`. Per payer, return the claims, the average days (one decimal), and the fastest and slowest. Slowest average first.

**Reference answer**

```sql
SELECT p.PayerName, COUNT(*) AS Claims,
       CAST(AVG(1.0 * DATEDIFF(day, cl.SubmittedDate, cl.AdjudicatedDate)) AS decimal(5,1)) AS AvgDays,
       MIN(DATEDIFF(day, cl.SubmittedDate, cl.AdjudicatedDate)) AS MinDays,
       MAX(DATEDIFF(day, cl.SubmittedDate, cl.AdjudicatedDate)) AS MaxDays
FROM healthcare.Claims cl
JOIN healthcare.PatientCoverages c ON c.CoverageID = cl.CoverageID
JOIN healthcare.InsurancePayers p ON p.PayerID = c.PayerID
WHERE cl.AdjudicatedDate IS NOT NULL
GROUP BY p.PayerName
ORDER BY AvgDays DESC, p.PayerName;
```

**Result on the full data:** 7 rows; the first 5:

| PayerName | Claims | AvgDays | MinDays | MaxDays |
|---|---|---|---|---|
| Prairie Care Plan | 18 | 21.4 | 10 | 30 |
| Medicare | 26 | 19.7 | 7 | 30 |
| Summit Health Plan | 36 | 19.7 | 8 | 30 |
| Blue Heron Health | 28 | 19.1 | 7 | 30 |
| Medicaid | 17 | 18.4 | 9 | 30 |

### HEALTHCARE-FULL-I09: Encounters without vitals

*Vital signs*

Per `EncounterType` (A office visit, B follow-up, C telehealth), count the encounters, those with at least one `Vitals` row and those without. Which type never has vitals?

**Reference answer**

```sql
SELECT e.EncounterType, COUNT(*) AS Encounters,
       SUM(CASE WHEN EXISTS (SELECT 1 FROM healthcare.Vitals v WHERE v.EncounterID = e.EncounterID) THEN 1 ELSE 0 END)
           AS WithVitals,
       SUM(CASE WHEN NOT EXISTS (SELECT 1 FROM healthcare.Vitals v WHERE v.EncounterID = e.EncounterID) THEN 1 ELSE 0 END)
           AS WithoutVitals
FROM healthcare.Encounters e
GROUP BY e.EncounterType
ORDER BY e.EncounterType;
```

**Result on the full data:** 3 rows:

| EncounterType | Encounters | WithVitals | WithoutVitals |
|---|---|---|---|
| A | 38 | 38 | 0 |
| B | 181 | 181 | 0 |
| C | 21 | 0 | 21 |

**Teaching note:** Telehealth (C) has no vitals by design. Joining to Vitals and counting would double-count encounters with two readings; EXISTS avoids that.

### HEALTHCARE-FULL-I10: Latest status matches the encounter

*Status history*

Find each encounter's latest status in `EncounterStatusHistory` (the row with the latest `ChangedAt`) and compare it with `Encounters.Status`. Return the encounters where they differ. How many are there?

**Reference answer**

```sql
WITH latest AS (
    SELECT EncounterID, ToStatus,
           ROW_NUMBER() OVER (PARTITION BY EncounterID ORDER BY ChangedAt DESC, StatusHistoryID DESC) AS rn
    FROM healthcare.EncounterStatusHistory
)
SELECT e.EncounterID, e.Status, l.ToStatus AS LatestHistoryStatus
FROM healthcare.Encounters e
JOIN latest l ON l.EncounterID = e.EncounterID AND l.rn = 1
WHERE l.ToStatus <> e.Status
ORDER BY e.EncounterID;
```

**Result on the full data:** 0 rows.

**Teaching note:** None: the history agrees with the current status. This is a standard reconciliation between a snapshot table and its event log.

### HEALTHCARE-FULL-I11: Encounters by body system

*Diagnoses*

Using each encounter's primary diagnosis (rank 1), count the encounters and the total charge per `BodySystem`.

**Reference answer**

```sql
SELECT d.BodySystem, COUNT(*) AS Encounters, SUM(e.Charge) AS TotalCharge
FROM healthcare.Encounters e
JOIN healthcare.EncounterDiagnoses ed ON ed.EncounterID = e.EncounterID AND ed.DiagnosisRank = 1
JOIN healthcare.Diagnoses d ON d.DiagnosisID = ed.DiagnosisID
GROUP BY d.BodySystem
ORDER BY Encounters DESC, d.BodySystem;
```

**Result on the full data:** 11 rows; the first 5:

| BodySystem | Encounters | TotalCharge |
|---|---|---|
| Endocrine | 40 | 5978 |
| Respiratory | 35 | 5848 |
| Neurological | 33 | 5057 |
| Mental Health | 25 | 3871 |
| Musculoskeletal | 24 | 3487 |

**Teaching note:** Joining all diagnoses instead of rank 1 would count an encounter's charge up to three times.

### HEALTHCARE-FULL-I12: Diagnoses per encounter

*Diagnoses*

What is the average number of coded diagnoses per encounter, per `EncounterType`? Include encounters with no diagnosis, if any (two decimals).

**Reference answer**

```sql
WITH n AS (
    SELECT e.EncounterID, e.EncounterType, COUNT(ed.EncounterDiagnosisID) AS Diagnoses
    FROM healthcare.Encounters e
    LEFT JOIN healthcare.EncounterDiagnoses ed ON ed.EncounterID = e.EncounterID
    GROUP BY e.EncounterID, e.EncounterType
)
SELECT EncounterType, COUNT(*) AS Encounters, CAST(AVG(1.0 * Diagnoses) AS decimal(4,2)) AS AvgDiagnoses
FROM n
GROUP BY EncounterType
ORDER BY EncounterType;
```

**Result on the full data:** 3 rows:

| EncounterType | Encounters | AvgDiagnoses |
|---|---|---|
| A | 38 | 1.76 |
| B | 181 | 1.67 |
| C | 21 | 1.43 |

### HEALTHCARE-FULL-I13: Coverage on the encounter date

*Coverage periods*

A coverage applies to an encounter when `StartDate <= EncounterDate` and (`EndDate` is NULL or `EndDate >= EncounterDate`). For `Closed` encounters, count how many had an active coverage and how many were self-pay.

**Reference answer**

```sql
SELECT CASE WHEN c.CoverageID IS NULL THEN 'Self-pay' ELSE 'Insured' END AS Coverage,
       COUNT(*) AS ClosedEncounters
FROM healthcare.Encounters e
LEFT JOIN healthcare.PatientCoverages c
       ON c.PatientID = e.PatientID AND c.StartDate <= e.EncounterDate
      AND (c.EndDate IS NULL OR c.EndDate >= e.EncounterDate)
WHERE e.Status = 'Closed'
GROUP BY CASE WHEN c.CoverageID IS NULL THEN 'Self-pay' ELSE 'Insured' END
ORDER BY Coverage;
```

**Result on the full data:** 2 rows:

| Coverage | ClosedEncounters |
|---|---|
| Insured | 181 |
| Self-pay | 23 |

**Teaching note:** The date conditions belong in the ON clause of the LEFT JOIN; in WHERE they would remove the self-pay encounters. The total stays 204 because coverage periods never overlap.

### HEALTHCARE-FULL-I14: Home and mailing side by side

*Addresses*

For the patients with two addresses, show one row each: `PatientNumber`, the `Home` city and the `Mailing` city (conditional aggregation, not two joins).

**Reference answer**

```sql
SELECT p.PatientNumber,
       MAX(CASE WHEN a.AddressType = 'Home' THEN a.City END) AS HomeCity,
       MAX(CASE WHEN a.AddressType = 'Mailing' THEN a.City END) AS MailingCity
FROM healthcare.Patients p
JOIN healthcare.PatientAddresses a ON a.PatientID = p.PatientID
GROUP BY p.PatientNumber
HAVING COUNT(*) = 2
ORDER BY p.PatientNumber;
```

**Result on the full data:** 29 rows; the first 5:

| PatientNumber | HomeCity | MailingCity |
|---|---|---|
| PT-0000004 | Pittsburgh | Dallas |
| PT-0000008 | Sacramento | Raleigh |
| PT-0000011 | Omaha | Tulsa |
| PT-0000015 | Tulsa | Detroit |
| PT-0000019 | Madison | Sacramento |

### HEALTHCARE-FULL-I15: Encounters without a prescription and drug cost

*Prescriptions*

The business asks for encounters **without** a prescription. Per `EncounterType` return the encounters, those without any prescription, that share in percent (one decimal), and the medication cost of the prescriptions written (`Quantity * UnitCost`, two decimals).

**Reference answer**

```sql
SELECT e.EncounterType, COUNT(*) AS Encounters,
       SUM(CASE WHEN rx.EncounterID IS NULL THEN 1 ELSE 0 END) AS WithoutPrescription,
       CAST(100.0 * SUM(CASE WHEN rx.EncounterID IS NULL THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,1)) AS WithoutPct,
       CAST(SUM(ISNULL(rx.DrugCost, 0)) AS decimal(12,2)) AS DrugCost
FROM healthcare.Encounters e
LEFT JOIN (SELECT p.EncounterID, SUM(p.Quantity * m.UnitCost) AS DrugCost
           FROM healthcare.Prescriptions p
           JOIN healthcare.Medications m ON m.MedicationID = p.MedicationID
           GROUP BY p.EncounterID) rx ON rx.EncounterID = e.EncounterID
GROUP BY e.EncounterType
ORDER BY e.EncounterType;
```

**Result on the full data:** 3 rows:

| EncounterType | Encounters | WithoutPrescription | WithoutPct | DrugCost |
|---|---|---|---|---|
| A | 38 | 6 | 15.8 | 309.90 |
| B | 181 | 66 | 36.5 | 1105.50 |
| C | 21 | 4 | 19 | 185.10 |

**Teaching note:** Aggregate prescriptions to one row per encounter before the LEFT JOIN, so an encounter is never counted twice. LEFT JOIN plus IS NULL finds the encounters with no prescription.

## Advanced

### HEALTHCARE-FULL-A01: Claim arithmetic audit

*Claims*

The claim rules are: for `Paid` claims, `AllowedAmount = PaidAmount + PatientResponsibility`; for `Denied` claims the patient owes the full charge (`PatientResponsibility = BilledAmount`, `PaidAmount = 0`); `Submitted` claims have no allowed, paid or patient amounts yet. Write one query that returns every claim breaking a rule, with `ClaimNumber`, `ClaimStatus` and the name of the broken rule.

**Reference answer**

```sql
SELECT ClaimNumber, ClaimStatus, 'Paid: allowed <> paid + patient' AS BrokenRule
FROM healthcare.Claims
WHERE ClaimStatus = 'Paid' AND AllowedAmount <> PaidAmount + PatientResponsibility
UNION ALL
SELECT ClaimNumber, ClaimStatus, 'Denied: patient must owe the full charge'
FROM healthcare.Claims
WHERE ClaimStatus = 'Denied' AND (PatientResponsibility <> BilledAmount OR PaidAmount <> 0)
UNION ALL
SELECT ClaimNumber, ClaimStatus, 'Submitted: amounts must be empty'
FROM healthcare.Claims
WHERE ClaimStatus = 'Submitted'
  AND (AllowedAmount IS NOT NULL OR PaidAmount IS NOT NULL OR PatientResponsibility IS NOT NULL);
```

**Result on the full data:** 0 rows.

**Teaching note:** The answer is no rows. Students must still prove each branch can fire: change one value in a copy and rerun. Watch NULLs: a comparison with NULL is never true, which is why Submitted needs IS NOT NULL.

### HEALTHCARE-FULL-A02: Claim integrity across tables

*Claims*

Check that every claim (1) bills exactly the encounter's `Charge`, (2) uses a coverage of the same patient as the encounter, and (3) uses a coverage active on the encounter date. Return the failing claims and the check they fail (one row per failure).

**Reference answer**

```sql
WITH x AS (
    SELECT cl.ClaimNumber, cl.BilledAmount, e.Charge, e.PatientID AS EncounterPatient, c.PatientID AS CoveragePatient,
           e.EncounterDate, c.StartDate, c.EndDate
    FROM healthcare.Claims cl
    JOIN healthcare.Encounters e ON e.EncounterID = cl.EncounterID
    JOIN healthcare.PatientCoverages c ON c.CoverageID = cl.CoverageID
)
SELECT ClaimNumber, 'billed <> encounter charge' AS FailedCheck FROM x WHERE BilledAmount <> Charge OR Charge IS NULL
UNION ALL
SELECT ClaimNumber, 'coverage of another patient' FROM x WHERE CoveragePatient <> EncounterPatient
UNION ALL
SELECT ClaimNumber, 'coverage not active on encounter date' FROM x
WHERE StartDate > EncounterDate OR (EndDate IS NOT NULL AND EndDate < EncounterDate);
```

**Result on the full data:** 0 rows.

### HEALTHCARE-FULL-A03: Encounters missing a claim

*Claims*

Claims are created for `Closed` encounters of insured patients. List the Closed encounters that had an active coverage on the encounter date but have no claim, and the claims attached to encounters that are not Closed. Label each row with the problem.

**Reference answer**

```sql
SELECT e.EncounterID, 'Closed and insured, but no claim' AS Problem
FROM healthcare.Encounters e
JOIN healthcare.PatientCoverages c
  ON c.PatientID = e.PatientID AND c.StartDate <= e.EncounterDate AND (c.EndDate IS NULL OR c.EndDate >= e.EncounterDate)
WHERE e.Status = 'Closed'
  AND NOT EXISTS (SELECT 1 FROM healthcare.Claims cl WHERE cl.EncounterID = e.EncounterID)
UNION ALL
SELECT e.EncounterID, 'claim on an encounter that is not Closed'
FROM healthcare.Encounters e
WHERE e.Status <> 'Closed'
  AND EXISTS (SELECT 1 FROM healthcare.Claims cl WHERE cl.EncounterID = e.EncounterID)
ORDER BY EncounterID;
```

**Result on the full data:** 0 rows.

### HEALTHCARE-FULL-A04: Time spent in each status

*Status history*

Using `LEAD` over the status history, compute how long each encounter stayed in `Pending` and in `Open` (minutes until the next status). Return the average hours (one decimal) per `EncounterType` for both steps.

**Reference answer**

```sql
WITH steps AS (
    SELECT h.EncounterID, h.ToStatus, h.ChangedAt,
           LEAD(h.ChangedAt) OVER (PARTITION BY h.EncounterID ORDER BY h.ChangedAt, h.StatusHistoryID) AS NextAt
    FROM healthcare.EncounterStatusHistory h
)
SELECT e.EncounterType,
       CAST(AVG(CASE WHEN s.ToStatus = 'Pending' THEN 1.0 * DATEDIFF(minute, s.ChangedAt, s.NextAt) END) / 60.0
            AS decimal(6,1)) AS AvgHoursPending,
       CAST(AVG(CASE WHEN s.ToStatus = 'Open' THEN 1.0 * DATEDIFF(minute, s.ChangedAt, s.NextAt) END) / 60.0
            AS decimal(6,1)) AS AvgHoursOpen
FROM steps s
JOIN healthcare.Encounters e ON e.EncounterID = s.EncounterID
WHERE s.NextAt IS NOT NULL
GROUP BY e.EncounterType
ORDER BY e.EncounterType;
```

**Result on the full data:** 3 rows:

| EncounterType | AvgHoursPending | AvgHoursOpen |
|---|---|---|
| A | 17.2 | 20.2 |
| B | 19.5 | 17.7 |
| C | 21.2 | 17.1 |

**Teaching note:** The last step of an encounter has no next status (LEAD is NULL) and is left out. AVG of int minutes is truncated in SQL Server, so the minutes are multiplied by 1.0 first.

### HEALTHCARE-FULL-A05: Encounters closed within a day

*Status history*

For encounters that reached `Closed`, measure the hours from the first status row to the `Closed` row. What percentage closed within 24 hours, per `EncounterType`?

**Reference answer**

```sql
WITH span AS (
    SELECT EncounterID,
           DATEDIFF(minute, MIN(ChangedAt), MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END)) AS Minutes
    FROM healthcare.EncounterStatusHistory
    GROUP BY EncounterID
    HAVING MAX(CASE WHEN ToStatus = 'Closed' THEN 1 ELSE 0 END) = 1
)
SELECT e.EncounterType, COUNT(*) AS ClosedEncounters,
       CAST(100.0 * SUM(CASE WHEN s.Minutes <= 24 * 60 THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,1)) AS PctWithin24h
FROM span s
JOIN healthcare.Encounters e ON e.EncounterID = s.EncounterID
GROUP BY e.EncounterType
ORDER BY e.EncounterType;
```

**Result on the full data:** 3 rows:

| EncounterType | ClosedEncounters | PctWithin24h |
|---|---|---|
| A | 38 | 21.1 |
| B | 145 | 20.7 |
| C | 21 | 14.3 |

### HEALTHCARE-FULL-A06: Plan switches

*Coverage periods*

Some patients changed insurer mid-year: the old coverage ends and a new one starts the next day. For each patient with more than one coverage, show `PatientNumber`, the old payer, the new payer, the old `EndDate` and the new `StartDate` (use `LAG` or a self-join).

**Reference answer**

```sql
WITH c AS (
    SELECT pc.PatientID, ip.PayerName, pc.StartDate, pc.EndDate,
           LAG(ip.PayerName) OVER (PARTITION BY pc.PatientID ORDER BY pc.StartDate) AS PreviousPayer,
           LAG(pc.EndDate) OVER (PARTITION BY pc.PatientID ORDER BY pc.StartDate) AS PreviousEnd
    FROM healthcare.PatientCoverages pc
    JOIN healthcare.InsurancePayers ip ON ip.PayerID = pc.PayerID
)
SELECT p.PatientNumber, c.PreviousPayer AS OldPayer, c.PayerName AS NewPayer, c.PreviousEnd AS OldEndDate,
       c.StartDate AS NewStartDate
FROM c
JOIN healthcare.Patients p ON p.PatientID = c.PatientID
WHERE c.PreviousPayer IS NOT NULL
ORDER BY p.PatientNumber;
```

**Result on the full data:** 5 rows:

| PatientNumber | OldPayer | NewPayer | OldEndDate | NewStartDate |
|---|---|---|---|---|
| PT-0000028 | Summit Health Plan | Prairie Care Plan | 2024-06-30 | 2024-07-01 |
| PT-0000034 | Blue Heron Health | Granite Mutual Health | 2024-06-30 | 2024-07-01 |
| PT-0000046 | Granite Mutual Health | Summit Health Plan | 2024-06-30 | 2024-07-01 |
| PT-0000069 | Granite Mutual Health | Blue Heron Health | 2024-06-30 | 2024-07-01 |
| PT-0000087 | Prairie Care Plan | Summit Health Plan | 2024-06-30 | 2024-07-01 |

### HEALTHCARE-FULL-A07: Overlapping coverage periods

*Coverage periods*

Two coverage periods of the same patient overlap when each starts before the other ends (an open `EndDate` means "still active"). Return every overlapping pair once (`CoverageID` of both). Then explain why an overlap would break the encounter-to-coverage join used in the claims questions.

**Reference answer**

```sql
SELECT a.PatientID, a.CoverageID AS CoverageA, b.CoverageID AS CoverageB
FROM healthcare.PatientCoverages a
JOIN healthcare.PatientCoverages b
  ON b.PatientID = a.PatientID AND a.CoverageID < b.CoverageID
 AND a.StartDate <= ISNULL(b.EndDate, CAST('9999-12-31' AS date))
 AND b.StartDate <= ISNULL(a.EndDate, CAST('9999-12-31' AS date))
ORDER BY a.PatientID;
```

**Result on the full data:** 0 rows.

**Teaching note:** No overlaps. With an overlap, an encounter date would match two coverages and the join would duplicate the encounter (and its charge).

### HEALTHCARE-FULL-A08: Monthly revenue cycle with a running total

*Claims*

Per month of `SubmittedDate` in 2024, return claims, billed, paid, patient responsibility and the billed amount still waiting (Submitted), plus a running total of paid across the year.

**Reference answer**

```sql
WITH m AS (
    SELECT MONTH(SubmittedDate) AS Month, COUNT(*) AS Claims, SUM(BilledAmount) AS Billed,
           SUM(ISNULL(PaidAmount, 0)) AS Paid, SUM(ISNULL(PatientResponsibility, 0)) AS PatientOwes,
           SUM(CASE WHEN ClaimStatus = 'Submitted' THEN BilledAmount ELSE 0 END) AS Waiting
    FROM healthcare.Claims
    WHERE YEAR(SubmittedDate) = 2024
    GROUP BY MONTH(SubmittedDate)
)
SELECT Month, Claims, Billed, Paid, PatientOwes, Waiting,
       SUM(Paid) OVER (ORDER BY Month ROWS UNBOUNDED PRECEDING) AS PaidYearToDate
FROM m
ORDER BY Month;
```

**Result on the full data:** 11 rows; the first 5:

| Month | Claims | Billed | Paid | PatientOwes | Waiting | PaidYearToDate |
|---|---|---|---|---|---|---|
| 1 | 15 | 1691 | 784.37 | 270 | 229 | 784.37 |
| 2 | 18 | 2576 | 1061.38 | 514 | 401 | 1845.75 |
| 3 | 21 | 3161 | 1551.22 | 653 | 232 | 3396.97 |
| 4 | 15 | 2535 | 1078.21 | 738 | 0 | 4475.18 |
| 5 | 19 | 2975 | 1369.29 | 545 | 197 | 5844.47 |

### HEALTHCARE-FULL-A09: Doctor scorecard without fan-out

*Scorecards*

One row per doctor: `DoctorName`, primary clinic, encounters, total charge, appointments, no-show rate (percent) and denied claims. Each measure comes from a different table: aggregate each one first, then join, so no total is multiplied.

**Reference answer**

```sql
WITH enc AS (
    SELECT DoctorID, COUNT(*) AS Encounters, SUM(Charge) AS TotalCharge FROM healthcare.Encounters GROUP BY DoctorID
), appt AS (
    SELECT DoctorID, COUNT(*) AS Appointments,
           SUM(CASE WHEN AppointmentStatus = 'NoShow' THEN 1 ELSE 0 END) AS NoShows
    FROM healthcare.Appointments GROUP BY DoctorID
), den AS (
    SELECT e.DoctorID, COUNT(*) AS DeniedClaims
    FROM healthcare.Claims cl JOIN healthcare.Encounters e ON e.EncounterID = cl.EncounterID
    WHERE cl.ClaimStatus = 'Denied' GROUP BY e.DoctorID
)
SELECT d.DoctorName, c.ClinicName AS PrimaryClinic, ISNULL(enc.Encounters, 0) AS Encounters, enc.TotalCharge,
       ISNULL(appt.Appointments, 0) AS Appointments,
       CAST(100.0 * appt.NoShows / NULLIF(appt.Appointments, 0) AS decimal(5,1)) AS NoShowRatePct,
       ISNULL(den.DeniedClaims, 0) AS DeniedClaims
FROM healthcare.Doctors d
JOIN healthcare.DoctorClinicAssignments a ON a.DoctorID = d.DoctorID AND a.IsPrimary = 1
JOIN healthcare.Clinics c ON c.ClinicID = a.ClinicID
LEFT JOIN enc ON enc.DoctorID = d.DoctorID
LEFT JOIN appt ON appt.DoctorID = d.DoctorID
LEFT JOIN den ON den.DoctorID = d.DoctorID
ORDER BY Encounters DESC, d.DoctorName;
```

**Result on the full data:** 50 rows; the first 5:

| DoctorName | PrimaryClinic | Encounters | TotalCharge | Appointments | NoShowRatePct | DeniedClaims |
|---|---|---|---|---|---|---|
| Dr. Alexander Garcia | AmeriMed Tulsa Family Clinic | 5 | 662 | 7 | 28.6 | 1 |
| Dr. Amelia Davis | AmeriMed Tampa Family Clinic | 5 | 867 | 6 | 0 | 0 |
| Dr. Amelia Reed | AmeriMed Raleigh Family Clinic | 5 | 736 | 8 | 25 | 0 |
| Dr. Avery Robinson | AmeriMed Chicago Family Clinic | 5 | 504 | 6 | 16.7 | 0 |
| Dr. Benjamin Walker | AmeriMed Phoenix Family Clinic | 5 | 658 | 7 | 14.3 | 0 |

**Teaching note:** Check: 50 doctors, encounters add up to 240. Joining Encounters and Appointments directly and counting would multiply both counts.

### HEALTHCARE-FULL-A10: Patient 360

*Scorecards*

One row per patient: `PatientNumber`, age on 2024-12-31, `Sex`, primary-address `State`, current payer (the coverage with no `EndDate`, else `Self-pay`), encounters, last encounter date, total billed on claims and total the patient owes (`PatientResponsibility`). Patients with no encounters still appear.

**Reference answer**

```sql
WITH enc AS (
    SELECT PatientID, COUNT(*) AS Encounters, MAX(EncounterDate) AS LastEncounter
    FROM healthcare.Encounters GROUP BY PatientID
), cl AS (
    SELECT e.PatientID, SUM(c.BilledAmount) AS Billed, SUM(ISNULL(c.PatientResponsibility, 0)) AS PatientOwes
    FROM healthcare.Claims c JOIN healthcare.Encounters e ON e.EncounterID = c.EncounterID
    GROUP BY e.PatientID
)
SELECT p.PatientNumber,
       DATEDIFF(year, d.DateOfBirth, CAST('2024-12-31' AS date))
       - CASE WHEN DATEADD(year, DATEDIFF(year, d.DateOfBirth, CAST('2024-12-31' AS date)), d.DateOfBirth)
                   > CAST('2024-12-31' AS date) THEN 1 ELSE 0 END AS Age,
       d.Sex, a.State, ISNULL(ip.PayerName, 'Self-pay') AS CurrentPayer,
       ISNULL(enc.Encounters, 0) AS Encounters, enc.LastEncounter,
       ISNULL(cl.Billed, 0) AS Billed, ISNULL(cl.PatientOwes, 0) AS PatientOwes
FROM healthcare.Patients p
JOIN healthcare.PatientDemographics d ON d.PatientID = p.PatientID
JOIN healthcare.PatientAddresses a ON a.PatientID = p.PatientID AND a.IsPrimary = 1
LEFT JOIN healthcare.PatientCoverages pc ON pc.PatientID = p.PatientID AND pc.EndDate IS NULL
LEFT JOIN healthcare.InsurancePayers ip ON ip.PayerID = pc.PayerID
LEFT JOIN enc ON enc.PatientID = p.PatientID
LEFT JOIN cl ON cl.PatientID = p.PatientID
ORDER BY p.PatientNumber;
```

**Result on the full data:** 100 rows; the first 5:

| PatientNumber | Age | Sex | State | CurrentPayer | Encounters | LastEncounter | Billed | PatientOwes |
|---|---|---|---|---|---|---|---|---|
| PT-0000001 | 63 | Male | WI | Summit Health Plan | 3 | 2024-10-17 | 481 | 70 |
| PT-0000002 | 43 | Female | TX | Self-pay | 3 | 2024-10-18 | 0 | 0 |
| PT-0000003 | 65 | Male | OR | Lakeview Medicare Advantage | 3 | 2024-10-20 | 403 | 100 |
| PT-0000004 | 77 | Female | PA | Medicare | 3 | 2024-10-21 | 408 | 80 |
| PT-0000005 | 73 | Male | FL | Lakeview Medicare Advantage | 3 | 2024-10-23 | 545 | 60 |

### HEALTHCARE-FULL-A11: Hypertension follow-up

*Clinical*

Find the patients with diagnosis `I10` (essential hypertension) at any rank on any encounter. For each, return `PatientNumber`, the number of encounters with vitals, the average systolic pressure across those readings (one decimal) and a flag `Uncontrolled` when the average is 140 or more.

**Reference answer**

```sql
WITH htn AS (
    SELECT DISTINCT e.PatientID
    FROM healthcare.EncounterDiagnoses ed
    JOIN healthcare.Diagnoses d ON d.DiagnosisID = ed.DiagnosisID
    JOIN healthcare.Encounters e ON e.EncounterID = ed.EncounterID
    WHERE d.DiagnosisCode = 'I10'
)
SELECT p.PatientNumber, COUNT(DISTINCT v.EncounterID) AS EncountersWithVitals,
       CAST(AVG(1.0 * v.SystolicBp) AS decimal(5,1)) AS AvgSystolic,
       CASE WHEN AVG(1.0 * v.SystolicBp) >= 140 THEN 'Uncontrolled' ELSE 'Controlled' END AS BpControl
FROM htn
JOIN healthcare.Patients p ON p.PatientID = htn.PatientID
JOIN healthcare.Encounters e ON e.PatientID = htn.PatientID
JOIN healthcare.Vitals v ON v.EncounterID = e.EncounterID
GROUP BY p.PatientNumber
ORDER BY AvgSystolic DESC, p.PatientNumber;
```

**Result on the full data:** 21 rows; the first 5:

| PatientNumber | EncountersWithVitals | AvgSystolic | BpControl |
|---|---|---|---|
| PT-0000075 | 2 | 146 | Uncontrolled |
| PT-0000095 | 2 | 145 | Uncontrolled |
| PT-0000003 | 2 | 144.5 | Uncontrolled |
| PT-0000005 | 3 | 143.7 | Uncontrolled |
| PT-0000064 | 1 | 141 | Uncontrolled |

### HEALTHCARE-FULL-A12: Follow-up intervals

*Clinical*

`ParentEncounterID` links a follow-up to an earlier encounter. For every follow-up, compute the days since its parent encounter. Return, per doctor of the follow-up, the follow-ups, average days (one decimal) and the longest gap.

**Reference answer**

```sql
SELECT d.DoctorName, COUNT(*) AS FollowUps,
       CAST(AVG(1.0 * DATEDIFF(day, parent.EncounterDate, child.EncounterDate)) AS decimal(6,1)) AS AvgDays,
       MAX(DATEDIFF(day, parent.EncounterDate, child.EncounterDate)) AS LongestGap
FROM healthcare.Encounters child
JOIN healthcare.Encounters parent ON parent.EncounterID = child.ParentEncounterID
JOIN healthcare.Doctors d ON d.DoctorID = child.DoctorID
GROUP BY d.DoctorName
ORDER BY FollowUps DESC, d.DoctorName;
```

**Result on the full data:** 50 rows; the first 5:

| DoctorName | FollowUps | AvgDays | LongestGap |
|---|---|---|---|
| Dr. Alexander Garcia | 3 | 145 | 145 |
| Dr. Amelia Davis | 3 | 145.3 | 146 |
| Dr. Amelia Reed | 3 | 145 | 145 |
| Dr. Avery Robinson | 3 | 145 | 145 |
| Dr. Benjamin Walker | 3 | 145.3 | 146 |

### HEALTHCARE-FULL-A13: Appointment to encounter start

*Appointments*

For `Completed` appointments, how many minutes passed between `ScheduledAt` and the encounter's `StartedAt`? Return per `VisitMode` the average, minimum and maximum minutes.

**Reference answer**

```sql
SELECT a.VisitMode, COUNT(*) AS Completed,
       CAST(AVG(1.0 * DATEDIFF(minute, a.ScheduledAt, e.StartedAt)) AS decimal(6,1)) AS AvgMinutes,
       MIN(DATEDIFF(minute, a.ScheduledAt, e.StartedAt)) AS MinMinutes,
       MAX(DATEDIFF(minute, a.ScheduledAt, e.StartedAt)) AS MaxMinutes
FROM healthcare.Appointments a
JOIN healthcare.Encounters e ON e.EncounterID = a.EncounterID
WHERE a.AppointmentStatus = 'Completed'
GROUP BY a.VisitMode
ORDER BY a.VisitMode;
```

**Result on the full data:** 2 rows:

| VisitMode | Completed | AvgMinutes | MinMinutes | MaxMinutes |
|---|---|---|---|---|
| InPerson | 219 | 10.7 | 0 | 20 |
| Telehealth | 21 | 10.7 | 0 | 20 |

### HEALTHCARE-FULL-A14: Top diagnoses within each body system

*Diagnoses*

Count how often each diagnosis is coded (any rank). Within each `BodySystem`, rank the diagnoses with `DENSE_RANK` and return the top 2 per system (ties included).

**Reference answer**

```sql
WITH n AS (
    SELECT d.BodySystem, d.DiagnosisCode, d.Description, COUNT(*) AS Coded
    FROM healthcare.EncounterDiagnoses ed
    JOIN healthcare.Diagnoses d ON d.DiagnosisID = ed.DiagnosisID
    GROUP BY d.BodySystem, d.DiagnosisCode, d.Description
), r AS (
    SELECT *, DENSE_RANK() OVER (PARTITION BY BodySystem ORDER BY Coded DESC) AS Rnk FROM n
)
SELECT BodySystem, Rnk, DiagnosisCode, Description, Coded
FROM r
WHERE Rnk <= 2
ORDER BY BodySystem, Rnk, DiagnosisCode;
```

**Result on the full data:** 18 rows; the first 5:

| BodySystem | Rnk | DiagnosisCode | Description | Coded |
|---|---|---|---|---|
| Cardiovascular | 1 | I10 | Essential hypertension | 23 |
| Digestive | 1 | K21.9 | Gastro-esophageal reflux disease | 23 |
| Endocrine | 1 | E11.9 | Type 2 diabetes without complications | 21 |
| Endocrine | 2 | E03.9 | Hypothyroidism, unspecified | 19 |
| Eye | 1 | H10.9 | Conjunctivitis, unspecified | 12 |

### HEALTHCARE-FULL-A15: Data-quality sweep

*Data quality*

Write one query that returns a row per check with the number of failing rows: (1) Completed appointments without an encounter, (2) encounters with more than one Completed appointment, (3) vitals on telehealth encounters, (4) patients without exactly one primary address, (5) patients without a demographics row, (6) encounters with no rank-1 diagnosis.

**Reference answer**

```sql
SELECT 'Completed appointment without encounter' AS CheckName, COUNT(*) AS Failures
FROM healthcare.Appointments WHERE AppointmentStatus = 'Completed' AND EncounterID IS NULL
UNION ALL
SELECT 'Encounter with several Completed appointments', COUNT(*) FROM (
    SELECT EncounterID FROM healthcare.Appointments WHERE AppointmentStatus = 'Completed'
    GROUP BY EncounterID HAVING COUNT(*) > 1) x
UNION ALL
SELECT 'Vitals on a telehealth encounter', COUNT(*)
FROM healthcare.Vitals v JOIN healthcare.Encounters e ON e.EncounterID = v.EncounterID WHERE e.EncounterType = 'C'
UNION ALL
SELECT 'Patient without exactly one primary address', COUNT(*) FROM healthcare.Patients p
WHERE (SELECT COUNT(*) FROM healthcare.PatientAddresses a WHERE a.PatientID = p.PatientID AND a.IsPrimary = 1) <> 1
UNION ALL
SELECT 'Patient without demographics', COUNT(*) FROM healthcare.Patients p
WHERE NOT EXISTS (SELECT 1 FROM healthcare.PatientDemographics d WHERE d.PatientID = p.PatientID)
UNION ALL
SELECT 'Encounter without a primary diagnosis', COUNT(*) FROM healthcare.Encounters e
WHERE NOT EXISTS (SELECT 1 FROM healthcare.EncounterDiagnoses ed WHERE ed.EncounterID = e.EncounterID
                  AND ed.DiagnosisRank = 1);
```

**Result on the full data:** 6 rows; the first 5:

| CheckName | Failures |
|---|---|
| Completed appointment without encounter | 0 |
| Encounter with several Completed appointments | 0 |
| Vitals on a telehealth encounter | 0 |
| Patient without exactly one primary address | 0 |
| Patient without demographics | 0 |

**Teaching note:** Every check returns 0 on this data. In a pipeline these rows feed an alert: any non-zero count stops the load.

## Expert

### HEALTHCARE-FULL-E01: An encounter fact view

*Reporting layer*

Create the view `healthcare.vw_EncounterFact` with **one row per encounter**: `EncounterID`,
`EncounterDate`, `EncounterType`, `Status`, `PatientID`, `DoctorID`, `ClinicID` (from the Completed appointment),
`PrimaryDiagnosisCode`, `HasVitals` (1 or 0), `ClaimStatus` (`No claim` when there is none), `Charge`, `PaidAmount`
and `PatientResponsibility`. Then query it: per clinic `Region` and `ClaimStatus`, the encounters and the total
charge.

Acceptance checks: the view has exactly 240 rows (one per encounter); the region query returns 16 rows, and the
first one is: Region = East, ClaimStatus = Denied, Encounters = 1, TotalCharge = 207, ViewRows = 240.

**Reference answer**

```sql
CREATE VIEW healthcare.vw_EncounterFact AS
SELECT e.EncounterID, e.EncounterDate, e.EncounterType, e.Status, e.PatientID, e.DoctorID, a.ClinicID,
       d.DiagnosisCode AS PrimaryDiagnosisCode,
       CASE WHEN EXISTS (SELECT 1 FROM healthcare.Vitals v WHERE v.EncounterID = e.EncounterID) THEN 1 ELSE 0 END
           AS HasVitals,
       ISNULL(cl.ClaimStatus, 'No claim') AS ClaimStatus, e.Charge, cl.PaidAmount, cl.PatientResponsibility
FROM healthcare.Encounters e
LEFT JOIN healthcare.Appointments a ON a.EncounterID = e.EncounterID AND a.AppointmentStatus = 'Completed'
LEFT JOIN healthcare.EncounterDiagnoses ed ON ed.EncounterID = e.EncounterID AND ed.DiagnosisRank = 1
LEFT JOIN healthcare.Diagnoses d ON d.DiagnosisID = ed.DiagnosisID
LEFT JOIN healthcare.Claims cl ON cl.EncounterID = e.EncounterID;
GO
SELECT c.Region, f.ClaimStatus, COUNT(*) AS Encounters, SUM(f.Charge) AS TotalCharge,
       (SELECT COUNT(*) FROM healthcare.vw_EncounterFact) AS ViewRows
FROM healthcare.vw_EncounterFact f
JOIN healthcare.Clinics c ON c.ClinicID = f.ClinicID
GROUP BY c.Region, f.ClaimStatus
ORDER BY c.Region, f.ClaimStatus;
```

**Result on the full data:** 16 rows; the first 5:

| Region | ClaimStatus | Encounters | TotalCharge | ViewRows |
|---|---|---|---|---|
| East | Denied | 1 | 207 | 240 |
| East | No claim | 9 | 1467 | 240 |
| East | Paid | 23 | 3676 | 240 |
| East | Submitted | 1 | 158 | 240 |
| North | Denied | 2 | 396 | 240 |

**Teaching note:** Every join must be at most one row per encounter: one Completed appointment, one rank-1 diagnosis, at most one claim, and vitals only through EXISTS. ViewRows is in the result to prove the grain. In SQL Server, CREATE VIEW must be the only statement in its batch (GO before the SELECT).

### HEALTHCARE-FULL-E02: Payer mix by quarter

*Revenue cycle*

For each quarter of 2024, split the charges of **Closed** encounters by payer type, using the coverage
active on the encounter date: `Commercial`, `Government` or `Self-pay` (no active coverage). Return `Quarter`,
`PayerType`, `Encounters`, `Charge` and the share of the quarter's charge in percent (one decimal). The shares of each
quarter must add up to 100.

Acceptance checks: 12 rows; the first is Quarter = 1, PayerType = Commercial, Encounters = 38, Charge = 5401, SharePct = 65.6.

**Reference answer**

```sql
WITH x AS (
    SELECT DATEPART(quarter, e.EncounterDate) AS Quarter, ISNULL(ip.PayerType, 'Self-pay') AS PayerType, e.Charge
    FROM healthcare.Encounters e
    LEFT JOIN healthcare.PatientCoverages pc
           ON pc.PatientID = e.PatientID AND pc.StartDate <= e.EncounterDate
          AND (pc.EndDate IS NULL OR pc.EndDate >= e.EncounterDate)
    LEFT JOIN healthcare.InsurancePayers ip ON ip.PayerID = pc.PayerID
    WHERE e.Status = 'Closed' AND YEAR(e.EncounterDate) = 2024
)
SELECT Quarter, PayerType, COUNT(*) AS Encounters, SUM(Charge) AS Charge,
       CAST(100.0 * SUM(Charge) / SUM(SUM(Charge)) OVER (PARTITION BY Quarter) AS decimal(5,1)) AS SharePct
FROM x
GROUP BY Quarter, PayerType
ORDER BY Quarter, PayerType;
```

**Result on the full data:** 12 rows; the first 5:

| Quarter | PayerType | Encounters | Charge | SharePct |
|---|---|---|---|---|
| 1 | Commercial | 38 | 5401 | 65.6 |
| 1 | Government | 17 | 2218 | 26.9 |
| 1 | Self-pay | 5 | 612 | 7.4 |
| 2 | Commercial | 37 | 5971 | 62 |
| 2 | Government | 15 | 2277 | 23.6 |

**Teaching note:** Rounded shares can add up to 99.9 or 100.1; say so when presenting.

### HEALTHCARE-FULL-E03: Accounts receivable aging

*Revenue cycle*

As of 2024-12-31, the money still to come in is (a) the billed amount of `Submitted` claims (from the
payer) and (b) the `PatientResponsibility` of Paid and Denied claims (from the patient; assume none of it is paid
yet). Age each amount from `SubmittedDate` (payer) or `AdjudicatedDate` (patient) into buckets `0-30`, `31-60`,
`61-90` and `90+` days, and return `Owner` (Payer or Patient), `Bucket`, `Items` and `Amount`.

Acceptance checks: 5 rows; the first is Owner = Patient, Bucket = 31-60, Items = 14, Amount = 425.

**Reference answer**

```sql
WITH ar AS (
    SELECT 'Payer' AS Owner, BilledAmount AS Amount, DATEDIFF(day, SubmittedDate, CAST('2024-12-31' AS date)) AS Days
    FROM healthcare.Claims WHERE ClaimStatus = 'Submitted'
    UNION ALL
    SELECT 'Patient', PatientResponsibility, DATEDIFF(day, AdjudicatedDate, CAST('2024-12-31' AS date))
    FROM healthcare.Claims WHERE ClaimStatus IN ('Paid', 'Denied') AND PatientResponsibility > 0
)
SELECT Owner,
       CASE WHEN Days <= 30 THEN '0-30' WHEN Days <= 60 THEN '31-60' WHEN Days <= 90 THEN '61-90' ELSE '90+' END AS Bucket,
       COUNT(*) AS Items, SUM(Amount) AS Amount
FROM ar
GROUP BY Owner, CASE WHEN Days <= 30 THEN '0-30' WHEN Days <= 60 THEN '31-60' WHEN Days <= 90 THEN '61-90' ELSE '90+' END
ORDER BY Owner, Bucket;
```

**Result on the full data:** 5 rows:

| Owner | Bucket | Items | Amount |
|---|---|---|---|
| Patient | 31-60 | 14 | 425 |
| Patient | 61-90 | 14 | 471 |
| Patient | 90+ | 121 | 4421 |
| Payer | 61-90 | 2 | 248 |
| Payer | 90+ | 13 | 2096 |

### HEALTHCARE-FULL-E04: Closing SLA by clinic

*Operations*

The target is to close an encounter within 48 hours of its first status row. For each clinic (where the
Completed appointment took place), return `ClinicName`, closed encounters, those that breached the SLA, the breach
rate in percent (one decimal) and the slowest close in hours (one decimal). Only clinics with at least one closed
encounter; highest breach rate first, then clinic name.

Acceptance checks: 22 rows; the first is ClinicName = AmeriMed Seattle Family Clinic, Closed = 11, Breaches = 7, BreachRatePct = 63.6, SlowestHours = 62.5.

**Reference answer**

```sql
WITH span AS (
    SELECT EncounterID,
           DATEDIFF(minute, MIN(ChangedAt), MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END)) AS Minutes
    FROM healthcare.EncounterStatusHistory
    GROUP BY EncounterID
    HAVING MAX(CASE WHEN ToStatus = 'Closed' THEN 1 ELSE 0 END) = 1
)
SELECT c.ClinicName, COUNT(*) AS Closed,
       SUM(CASE WHEN s.Minutes > 48 * 60 THEN 1 ELSE 0 END) AS Breaches,
       CAST(100.0 * SUM(CASE WHEN s.Minutes > 48 * 60 THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,1)) AS BreachRatePct,
       CAST(MAX(s.Minutes) / 60.0 AS decimal(7,1)) AS SlowestHours
FROM span s
JOIN healthcare.Appointments a ON a.EncounterID = s.EncounterID AND a.AppointmentStatus = 'Completed'
JOIN healthcare.Clinics c ON c.ClinicID = a.ClinicID
GROUP BY c.ClinicName
ORDER BY BreachRatePct DESC, c.ClinicName;
```

**Result on the full data:** 22 rows; the first 5:

| ClinicName | Closed | Breaches | BreachRatePct | SlowestHours |
|---|---|---|---|---|
| AmeriMed Seattle Family Clinic | 11 | 7 | 63.6 | 62.5 |
| AmeriMed Nashville Family Clinic | 5 | 2 | 40 | 58.1 |
| AmeriMed Miami Family Clinic | 11 | 4 | 36.4 | 64.7 |
| AmeriMed Boise Family Clinic | 14 | 5 | 35.7 | 56.7 |
| AmeriMed Denver Family Clinic | 10 | 3 | 30 | 64.1 |

### HEALTHCARE-FULL-E05: Appointment-to-cash funnel by region

*Revenue cycle*

Follow every appointment through the business, per clinic `Region`: appointments booked, appointments
completed (they became an encounter), encounters `Closed`, closed encounters with a claim, claims `Paid`, and the paid
amount. Add two conversion rates in percent (one decimal): completed / booked and paid / claimed. Regions in name order.
Each count must be computed at its own grain, so no stage is multiplied by another.

Acceptance checks: 4 rows, and the booked appointments add up to 315; the first row is Region = East, Booked = 51, Completed = 34, Closed = 27, Claimed = 25, Paid = 23, PaidAmount = 2013.10, CompletionPct = 66.7, PaidOfClaimedPct = 92.

**Reference answer**

```sql
WITH stages AS (
    SELECT c.Region,
           a.AppointmentID,
           CASE WHEN a.AppointmentStatus = 'Completed' THEN 1 ELSE 0 END AS Completed,
           CASE WHEN e.Status = 'Closed' THEN 1 ELSE 0 END AS Closed,
           CASE WHEN cl.ClaimID IS NOT NULL THEN 1 ELSE 0 END AS Claimed,
           CASE WHEN cl.ClaimStatus = 'Paid' THEN 1 ELSE 0 END AS Paid,
           ISNULL(cl.PaidAmount, 0) AS PaidAmount
    FROM healthcare.Appointments a
    JOIN healthcare.Clinics c ON c.ClinicID = a.ClinicID
    LEFT JOIN healthcare.Encounters e ON e.EncounterID = a.EncounterID
    LEFT JOIN healthcare.Claims cl ON cl.EncounterID = e.EncounterID
)
SELECT Region, COUNT(*) AS Booked, SUM(Completed) AS Completed, SUM(Closed) AS Closed, SUM(Claimed) AS Claimed,
       SUM(Paid) AS Paid, SUM(PaidAmount) AS PaidAmount,
       CAST(100.0 * SUM(Completed) / COUNT(*) AS decimal(5,1)) AS CompletionPct,
       CAST(100.0 * SUM(Paid) / NULLIF(SUM(Claimed), 0) AS decimal(5,1)) AS PaidOfClaimedPct
FROM stages
GROUP BY Region
ORDER BY Region;
```

**Result on the full data:** 4 rows:

| Region | Booked | Completed | Closed | Claimed | Paid | PaidAmount | CompletionPct | PaidOfClaimedPct |
|---|---|---|---|---|---|---|---|---|
| East | 51 | 34 | 27 | 25 | 23 | 2013.10 | 66.7 | 92 |
| North | 73 | 58 | 49 | 45 | 39 | 3265.58 | 79.5 | 86.7 |
| South | 115 | 90 | 78 | 65 | 58 | 4943.44 | 78.3 | 89.2 |
| West | 76 | 58 | 50 | 46 | 39 | 2874.38 | 76.3 | 84.8 |

**Teaching note:** One row per appointment is the safe grain: each appointment has at most one encounter and each encounter at most one claim, so the LEFT JOINs never add rows. Check the totals against the tables: 315 appointments, 240 encounters, 181 claims.
