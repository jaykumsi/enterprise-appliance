# AmeriMed Healthcare: full source system

[Domain guide](../../domain.html) · [Full data dictionary](../../lakehouse/README.md) · [Course table definitions](DOMAIN_GUIDE.md) · [All assignments](README.md)

These questions use the whole AmeriMed source system, not only the five course tables: clinics and where doctors work, patient demographics and addresses, insurance payers and coverage periods, appointments, coded diagnoses, vital signs, insurance claims and the encounter status history. They are the questions a healthcare data team answers every week: no-show rates, payer mix, denials, days to payment, patient 360 views and data-quality checks. Read the [full data dictionary](../../lakehouse/README.md) first: it states the business rules (for example, which coverage applies to an encounter) that the questions rely on.

**Setup.** Run [`sql/full/schema_solution.sql`](../full/schema_solution.sql) and then [`sql/full/data_setup.sql`](../full/data_setup.sql) in an empty practice database. That creates all 17 tables of the `healthcare` schema with 2,831 rows. The course tables have the same rows as `sql/data_setup.sql`, so your other assignments still work on it.

Tables added around the course tables: `Clinics`, `DoctorClinicAssignments`, `PatientDemographics`, `PatientAddresses`, `InsurancePayers`, `PatientCoverages`, `Appointments`, `Diagnoses`, `EncounterDiagnoses`, `Vitals`, `Claims`, `EncounterStatusHistory`.

**50 questions:** 15 Beginner, 15 Intermediate, 15 Advanced, 5 Expert. Beginner uses one idea, Intermediate combines tables, Advanced needs several steps and care with grain and NULLs, and Expert questions are small projects with the expected result stated, so you can check your own answer.

## Beginner

### HEALTHCARE-FULL-B01: Clinic directory

*Reference data*

List every clinic with `ClinicCode`, `ClinicName`, `City`, `State` and `Region`, ordered by `Region` and then `ClinicName`.

### HEALTHCARE-FULL-B02: Clinics per region

*Reference data*

How many clinics are there in each region? Return `Region` and `Clinics`, largest first.

### HEALTHCARE-FULL-B03: Payers by type

*Reference data*

Count the insurance payers by `PayerType` (Commercial or Government) and list their names in one comma-separated column, alphabetically.

### HEALTHCARE-FULL-B04: Diagnosis catalog by body system

*Reference data*

Count the diagnoses in the catalog per `BodySystem`. Order by the count (largest first), then the body system.

### HEALTHCARE-FULL-B05: Patients born before 1960

*One-to-one details*

`PatientDemographics` has one row per patient (its key is `PatientID`). List `PatientNumber`, `PatientName`, `DateOfBirth` and `Sex` of the patients born before 1960-01-01, oldest first.

### HEALTHCARE-FULL-B06: Primary address of every patient

*Addresses*

Every patient has exactly one primary address (`IsPrimary = 1`). Return `PatientNumber`, `City`, `State` and `PostalCode` of each patient's primary address, ordered by `PatientNumber`. How many rows do you get?

### HEALTHCARE-FULL-B07: Patients with a mailing address

*Addresses*

Which patients also have a `Mailing` address? Return `PatientNumber`, `PatientName` and the mailing `City`, ordered by `PatientNumber`.

### HEALTHCARE-FULL-B08: Appointment outcomes

*Appointments*

Count the appointments per `AppointmentStatus` and show each status as a percentage of all appointments (one decimal).

### HEALTHCARE-FULL-B09: Visit mode by outcome

*Appointments*

Show one row per `VisitMode` (InPerson, Telehealth) with three columns: how many appointments were `Completed`, `NoShow` and `Cancelled`.

### HEALTHCARE-FULL-B10: Claims by status

*Claims*

For each `ClaimStatus` return the number of claims, the total `BilledAmount` and the total `PaidAmount`. What do you see for `Submitted` claims, and why?

### HEALTHCARE-FULL-B11: Vital sign ranges

*Vital signs*

From `Vitals`, return the number of readings, the average systolic and diastolic blood pressure (one decimal) and the lowest and highest heart rate.

### HEALTHCARE-FULL-B12: Medication spend

*Prescriptions*

Which medications cost the most? For each prescribed medication return `MedicationCode`, `MedicationName`, the number of prescriptions, the total `Quantity` and the cost `SUM(Quantity * UnitCost)`. Show the ten highest costs.

### HEALTHCARE-FULL-B13: Current coverages per payer

*Coverage periods*

A coverage with no `EndDate` is still active. Count the active coverages per payer: `PayerName`, `PayerType`, `ActiveCoverages`, largest first.

### HEALTHCARE-FULL-B14: Each doctor's primary clinic

*Doctors and clinics*

Every doctor has one primary clinic (`DoctorClinicAssignments.IsPrimary = 1`). List `DoctorName`, `ClinicName` and `City`, ordered by `DoctorName`.

### HEALTHCARE-FULL-B15: Most common primary diagnoses

*Diagnoses*

Rank 1 in `EncounterDiagnoses` is the primary diagnosis of an encounter. Count the encounters per primary diagnosis: `DiagnosisCode`, `Description`, `Encounters`, most frequent first.

## Intermediate

### HEALTHCARE-FULL-I01: Self-pay patients

*Coverage periods*

Which patients have never had insurance coverage (no row in `PatientCoverages`)? Use `NOT EXISTS`. Return `PatientNumber` and `PatientName`.

### HEALTHCARE-FULL-I02: Age bands on 2024-12-31

*One-to-one details*

Compute each patient's age in whole years on 2024-12-31 (a birthday later in the year has not happened yet) and count the patients per band: `0-17`, `18-39`, `40-64`, `65+`.

### HEALTHCARE-FULL-I03: No-show rate per clinic

*Appointments*

For each clinic with at least 10 appointments, return `ClinicName`, the number of appointments, the number of no-shows and the no-show rate in percent (one decimal). Highest rate first.

### HEALTHCARE-FULL-I04: Doctors who cover two clinics

*Doctors and clinics*

Which doctors work at more than one clinic? Return `DoctorName`, the number of clinics, and the clinic names in one column with the primary clinic first.

### HEALTHCARE-FULL-I05: Where encounters happen

*Appointments*

An encounter takes place at the clinic of its `Completed` appointment. Count the encounters per clinic `Region` and give the total charge. Check that the counts add up to the number of encounters.

### HEALTHCARE-FULL-I06: Collection rate per payer

*Claims*

For `Paid` claims, return per payer: `PayerName`, the number of claims, total billed, total paid and the collection rate (paid / billed, in percent, one decimal). Claims reach the payer through the coverage. Lowest rate first.

### HEALTHCARE-FULL-I07: Denial rate by payer type

*Claims*

Among adjudicated claims (`Paid` or `Denied`), what share was denied for Commercial and for Government payers? Return `PayerType`, adjudicated claims, denied claims and the denial rate in percent.

### HEALTHCARE-FULL-I08: Days to adjudicate

*Claims*

For adjudicated claims, compute the days from `SubmittedDate` to `AdjudicatedDate`. Per payer, return the claims, the average days (one decimal), and the fastest and slowest. Slowest average first.

### HEALTHCARE-FULL-I09: Encounters without vitals

*Vital signs*

Per `EncounterType` (A office visit, B follow-up, C telehealth), count the encounters, those with at least one `Vitals` row and those without. Which type never has vitals?

### HEALTHCARE-FULL-I10: Latest status matches the encounter

*Status history*

Find each encounter's latest status in `EncounterStatusHistory` (the row with the latest `ChangedAt`) and compare it with `Encounters.Status`. Return the encounters where they differ. How many are there?

### HEALTHCARE-FULL-I11: Encounters by body system

*Diagnoses*

Using each encounter's primary diagnosis (rank 1), count the encounters and the total charge per `BodySystem`.

### HEALTHCARE-FULL-I12: Diagnoses per encounter

*Diagnoses*

What is the average number of coded diagnoses per encounter, per `EncounterType`? Include encounters with no diagnosis, if any (two decimals).

### HEALTHCARE-FULL-I13: Coverage on the encounter date

*Coverage periods*

A coverage applies to an encounter when `StartDate <= EncounterDate` and (`EndDate` is NULL or `EndDate >= EncounterDate`). For `Closed` encounters, count how many had an active coverage and how many were self-pay.

### HEALTHCARE-FULL-I14: Home and mailing side by side

*Addresses*

For the patients with two addresses, show one row each: `PatientNumber`, the `Home` city and the `Mailing` city (conditional aggregation, not two joins).

### HEALTHCARE-FULL-I15: Encounters without a prescription and drug cost

*Prescriptions*

The business asks for encounters **without** a prescription. Per `EncounterType` return the encounters, those without any prescription, that share in percent (one decimal), and the medication cost of the prescriptions written (`Quantity * UnitCost`, two decimals).

## Advanced

### HEALTHCARE-FULL-A01: Claim arithmetic audit

*Claims*

The claim rules are: for `Paid` claims, `AllowedAmount = PaidAmount + PatientResponsibility`; for `Denied` claims the patient owes the full charge (`PatientResponsibility = BilledAmount`, `PaidAmount = 0`); `Submitted` claims have no allowed, paid or patient amounts yet. Write one query that returns every claim breaking a rule, with `ClaimNumber`, `ClaimStatus` and the name of the broken rule.

### HEALTHCARE-FULL-A02: Claim integrity across tables

*Claims*

Check that every claim (1) bills exactly the encounter's `Charge`, (2) uses a coverage of the same patient as the encounter, and (3) uses a coverage active on the encounter date. Return the failing claims and the check they fail (one row per failure).

### HEALTHCARE-FULL-A03: Encounters missing a claim

*Claims*

Claims are created for `Closed` encounters of insured patients. List the Closed encounters that had an active coverage on the encounter date but have no claim, and the claims attached to encounters that are not Closed. Label each row with the problem.

### HEALTHCARE-FULL-A04: Time spent in each status

*Status history*

Using `LEAD` over the status history, compute how long each encounter stayed in `Pending` and in `Open` (minutes until the next status). Return the average hours (one decimal) per `EncounterType` for both steps.

### HEALTHCARE-FULL-A05: Encounters closed within a day

*Status history*

For encounters that reached `Closed`, measure the hours from the first status row to the `Closed` row. What percentage closed within 24 hours, per `EncounterType`?

### HEALTHCARE-FULL-A06: Plan switches

*Coverage periods*

Some patients changed insurer mid-year: the old coverage ends and a new one starts the next day. For each patient with more than one coverage, show `PatientNumber`, the old payer, the new payer, the old `EndDate` and the new `StartDate` (use `LAG` or a self-join).

### HEALTHCARE-FULL-A07: Overlapping coverage periods

*Coverage periods*

Two coverage periods of the same patient overlap when each starts before the other ends (an open `EndDate` means "still active"). Return every overlapping pair once (`CoverageID` of both). Then explain why an overlap would break the encounter-to-coverage join used in the claims questions.

### HEALTHCARE-FULL-A08: Monthly revenue cycle with a running total

*Claims*

Per month of `SubmittedDate` in 2024, return claims, billed, paid, patient responsibility and the billed amount still waiting (Submitted), plus a running total of paid across the year.

### HEALTHCARE-FULL-A09: Doctor scorecard without fan-out

*Scorecards*

One row per doctor: `DoctorName`, primary clinic, encounters, total charge, appointments, no-show rate (percent) and denied claims. Each measure comes from a different table: aggregate each one first, then join, so no total is multiplied.

### HEALTHCARE-FULL-A10: Patient 360

*Scorecards*

One row per patient: `PatientNumber`, age on 2024-12-31, `Sex`, primary-address `State`, current payer (the coverage with no `EndDate`, else `Self-pay`), encounters, last encounter date, total billed on claims and total the patient owes (`PatientResponsibility`). Patients with no encounters still appear.

### HEALTHCARE-FULL-A11: Hypertension follow-up

*Clinical*

Find the patients with diagnosis `I10` (essential hypertension) at any rank on any encounter. For each, return `PatientNumber`, the number of encounters with vitals, the average systolic pressure across those readings (one decimal) and a flag `Uncontrolled` when the average is 140 or more.

### HEALTHCARE-FULL-A12: Follow-up intervals

*Clinical*

`ParentEncounterID` links a follow-up to an earlier encounter. For every follow-up, compute the days since its parent encounter. Return, per doctor of the follow-up, the follow-ups, average days (one decimal) and the longest gap.

### HEALTHCARE-FULL-A13: Appointment to encounter start

*Appointments*

For `Completed` appointments, how many minutes passed between `ScheduledAt` and the encounter's `StartedAt`? Return per `VisitMode` the average, minimum and maximum minutes.

### HEALTHCARE-FULL-A14: Top diagnoses within each body system

*Diagnoses*

Count how often each diagnosis is coded (any rank). Within each `BodySystem`, rank the diagnoses with `DENSE_RANK` and return the top 2 per system (ties included).

### HEALTHCARE-FULL-A15: Data-quality sweep

*Data quality*

Write one query that returns a row per check with the number of failing rows: (1) Completed appointments without an encounter, (2) encounters with more than one Completed appointment, (3) vitals on telehealth encounters, (4) patients without exactly one primary address, (5) patients without a demographics row, (6) encounters with no rank-1 diagnosis.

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

### HEALTHCARE-FULL-E02: Payer mix by quarter

*Revenue cycle*

For each quarter of 2024, split the charges of **Closed** encounters by payer type, using the coverage
active on the encounter date: `Commercial`, `Government` or `Self-pay` (no active coverage). Return `Quarter`,
`PayerType`, `Encounters`, `Charge` and the share of the quarter's charge in percent (one decimal). The shares of each
quarter must add up to 100.

Acceptance checks: 12 rows; the first is Quarter = 1, PayerType = Commercial, Encounters = 38, Charge = 5401, SharePct = 65.6.

### HEALTHCARE-FULL-E03: Accounts receivable aging

*Revenue cycle*

As of 2024-12-31, the money still to come in is (a) the billed amount of `Submitted` claims (from the
payer) and (b) the `PatientResponsibility` of Paid and Denied claims (from the patient; assume none of it is paid
yet). Age each amount from `SubmittedDate` (payer) or `AdjudicatedDate` (patient) into buckets `0-30`, `31-60`,
`61-90` and `90+` days, and return `Owner` (Payer or Patient), `Bucket`, `Items` and `Amount`.

Acceptance checks: 5 rows; the first is Owner = Patient, Bucket = 31-60, Items = 14, Amount = 425.

### HEALTHCARE-FULL-E04: Closing SLA by clinic

*Operations*

The target is to close an encounter within 48 hours of its first status row. For each clinic (where the
Completed appointment took place), return `ClinicName`, closed encounters, those that breached the SLA, the breach
rate in percent (one decimal) and the slowest close in hours (one decimal). Only clinics with at least one closed
encounter; highest breach rate first, then clinic name.

Acceptance checks: 22 rows; the first is ClinicName = AmeriMed Seattle Family Clinic, Closed = 11, Breaches = 7, BreachRatePct = 63.6, SlowestHours = 62.5.

### HEALTHCARE-FULL-E05: Appointment-to-cash funnel by region

*Revenue cycle*

Follow every appointment through the business, per clinic `Region`: appointments booked, appointments
completed (they became an encounter), encounters `Closed`, closed encounters with a claim, claims `Paid`, and the paid
amount. Add two conversion rates in percent (one decimal): completed / booked and paid / claimed. Regions in name order.
Each count must be computed at its own grain, so no stage is multiplied by another.

Acceptance checks: 4 rows, and the booked appointments add up to 315; the first row is Region = East, Booked = 51, Completed = 34, Closed = 27, Claimed = 25, Paid = 23, PaidAmount = 2013.10, CompletionPct = 66.7, PaidOfClaimedPct = 92.
