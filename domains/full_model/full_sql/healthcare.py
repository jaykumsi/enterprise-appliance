"""AmeriMed Healthcare: SQL questions on the full source system (all 17 tables). Built by full_sql_bank.py."""
B, I, A, E = 'Beginner', 'Intermediate', 'Advanced', 'Expert'

COMPANY = 'AmeriMed Healthcare'
INTRO = ('These questions use the whole AmeriMed source system, not only the five course tables: clinics and where '
         'doctors work, patient demographics and addresses, insurance payers and coverage periods, appointments, '
         'coded diagnoses, vital signs, insurance claims and the encounter status history. They are the questions a '
         'healthcare data team answers every week: no-show rates, payer mix, denials, days to payment, patient 360 '
         'views and data-quality checks. Read the [full data dictionary](../../lakehouse/README.md) first: it states '
         'the business rules (for example, which coverage applies to an encounter) that the questions rely on.')

QUESTIONS = [
    # ------------------------------------------------------------------ Beginner
    dict(level=B, sub='Reference data', title='Clinic directory',
         q='List every clinic with `ClinicCode`, `ClinicName`, `City`, `State` and `Region`, ordered by `Region` and '
           'then `ClinicName`.',
         sql='''SELECT ClinicCode, ClinicName, City, State, Region
FROM healthcare.Clinics
ORDER BY Region, ClinicName''',
         expect=lambda d: len(d) == 25),
    dict(level=B, sub='Reference data', title='Clinics per region',
         q='How many clinics are there in each region? Return `Region` and `Clinics`, largest first.',
         sql='''SELECT Region, COUNT(*) AS Clinics
FROM healthcare.Clinics
GROUP BY Region
ORDER BY Clinics DESC, Region'''),
    dict(level=B, sub='Reference data', title='Payers by type',
         q='Count the insurance payers by `PayerType` (Commercial or Government) and list their names in one '
           'comma-separated column, alphabetically.',
         sql='''SELECT PayerType, COUNT(*) AS Payers,
       STRING_AGG(PayerName, ', ') WITHIN GROUP (ORDER BY PayerName) AS PayerNames
FROM healthcare.InsurancePayers
GROUP BY PayerType
ORDER BY PayerType'''),
    dict(level=B, sub='Reference data', title='Diagnosis catalog by body system',
         q='Count the diagnoses in the catalog per `BodySystem`. Order by the count (largest first), then the body '
           'system.',
         sql='''SELECT BodySystem, COUNT(*) AS Diagnoses
FROM healthcare.Diagnoses
GROUP BY BodySystem
ORDER BY Diagnoses DESC, BodySystem'''),
    dict(level=B, sub='One-to-one details', title='Patients born before 1960',
         q='`PatientDemographics` has one row per patient (its key is `PatientID`). List `PatientNumber`, '
           '`PatientName`, `DateOfBirth` and `Sex` of the patients born before 1960-01-01, oldest first.',
         sql='''SELECT p.PatientNumber, p.PatientName, d.DateOfBirth, d.Sex
FROM healthcare.Patients p
JOIN healthcare.PatientDemographics d ON d.PatientID = p.PatientID
WHERE d.DateOfBirth < CAST('1960-01-01' AS date)
ORDER BY d.DateOfBirth''',
         note='A one-to-one join never multiplies rows: check that the count matches the filter on '
              'PatientDemographics alone.'),
    dict(level=B, sub='Addresses', title='Primary address of every patient',
         q='Every patient has exactly one primary address (`IsPrimary = 1`). Return `PatientNumber`, `City`, `State` '
           'and `PostalCode` of each patient\'s primary address, ordered by `PatientNumber`. How many rows do you get?',
         sql='''SELECT p.PatientNumber, a.City, a.State, a.PostalCode
FROM healthcare.Patients p
JOIN healthcare.PatientAddresses a ON a.PatientID = p.PatientID AND a.IsPrimary = 1
ORDER BY p.PatientNumber''',
         expect=lambda d: len(d) == 100,
         note='100 rows, one per patient. Putting the IsPrimary filter in the ON clause or the WHERE clause gives the '
              'same result for an inner join; discuss why it matters for a LEFT JOIN.'),
    dict(level=B, sub='Addresses', title='Patients with a mailing address',
         q='Which patients also have a `Mailing` address? Return `PatientNumber`, `PatientName` and the mailing '
           '`City`, ordered by `PatientNumber`.',
         sql='''SELECT p.PatientNumber, p.PatientName, a.City AS MailingCity
FROM healthcare.Patients p
JOIN healthcare.PatientAddresses a ON a.PatientID = p.PatientID
WHERE a.AddressType = 'Mailing'
ORDER BY p.PatientNumber'''),
    dict(level=B, sub='Appointments', title='Appointment outcomes',
         q='Count the appointments per `AppointmentStatus` and show each status as a percentage of all appointments '
           '(one decimal).',
         sql='''SELECT AppointmentStatus, COUNT(*) AS Appointments,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS decimal(5,1)) AS PctOfAll
FROM healthcare.Appointments
GROUP BY AppointmentStatus
ORDER BY Appointments DESC''',
         note='SUM(COUNT(*)) OVER () is the grand total next to each group: a window over the grouped result.'),
    dict(level=B, sub='Appointments', title='Visit mode by outcome',
         q='Show one row per `VisitMode` (InPerson, Telehealth) with three columns: how many appointments were '
           '`Completed`, `NoShow` and `Cancelled`.',
         sql='''SELECT VisitMode,
       SUM(CASE WHEN AppointmentStatus = 'Completed' THEN 1 ELSE 0 END) AS Completed,
       SUM(CASE WHEN AppointmentStatus = 'NoShow' THEN 1 ELSE 0 END) AS NoShow,
       SUM(CASE WHEN AppointmentStatus = 'Cancelled' THEN 1 ELSE 0 END) AS Cancelled
FROM healthcare.Appointments
GROUP BY VisitMode
ORDER BY VisitMode'''),
    dict(level=B, sub='Claims', title='Claims by status',
         q='For each `ClaimStatus` return the number of claims, the total `BilledAmount` and the total `PaidAmount`. '
           'What do you see for `Submitted` claims, and why?',
         sql='''SELECT ClaimStatus, COUNT(*) AS Claims, SUM(BilledAmount) AS Billed, SUM(PaidAmount) AS Paid
FROM healthcare.Claims
GROUP BY ClaimStatus
ORDER BY ClaimStatus''',
         note='Submitted claims are not adjudicated yet, so PaidAmount is NULL and SUM returns NULL, not 0. Denied '
              'claims have PaidAmount 0: a real zero.'),
    dict(level=B, sub='Vital signs', title='Vital sign ranges',
         q='From `Vitals`, return the number of readings, the average systolic and diastolic blood pressure (one '
           'decimal) and the lowest and highest heart rate.',
         sql='''SELECT COUNT(*) AS Readings,
       CAST(AVG(1.0 * SystolicBp) AS decimal(5,1)) AS AvgSystolic,
       CAST(AVG(1.0 * DiastolicBp) AS decimal(5,1)) AS AvgDiastolic,
       MIN(HeartRate) AS MinHeartRate, MAX(HeartRate) AS MaxHeartRate
FROM healthcare.Vitals''',
         note='AVG of an int column is an int in SQL Server: multiply by 1.0 first.'),
    dict(level=B, sub='Prescriptions', title='Medication spend',
         q='Which medications cost the most? For each prescribed medication return `MedicationCode`, '
           '`MedicationName`, the number of prescriptions, the total `Quantity` and the cost '
           '`SUM(Quantity * UnitCost)`. Show the ten highest costs.',
         sql='''SELECT m.MedicationCode, m.MedicationName, COUNT(*) AS Prescriptions, SUM(p.Quantity) AS TotalQuantity,
       SUM(p.Quantity * m.UnitCost) AS Cost
FROM healthcare.Prescriptions p
JOIN healthcare.Medications m ON m.MedicationID = p.MedicationID
GROUP BY m.MedicationCode, m.MedicationName
ORDER BY Cost DESC, m.MedicationName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY'''),
    dict(level=B, sub='Coverage periods', title='Current coverages per payer',
         q='A coverage with no `EndDate` is still active. Count the active coverages per payer: `PayerName`, '
           '`PayerType`, `ActiveCoverages`, largest first.',
         sql='''SELECT p.PayerName, p.PayerType, COUNT(*) AS ActiveCoverages
FROM healthcare.PatientCoverages c
JOIN healthcare.InsurancePayers p ON p.PayerID = c.PayerID
WHERE c.EndDate IS NULL
GROUP BY p.PayerName, p.PayerType
ORDER BY ActiveCoverages DESC, p.PayerName'''),
    dict(level=B, sub='Doctors and clinics', title="Each doctor's primary clinic",
         q='Every doctor has one primary clinic (`DoctorClinicAssignments.IsPrimary = 1`). List `DoctorName`, '
           '`ClinicName` and `City`, ordered by `DoctorName`.',
         sql='''SELECT d.DoctorName, c.ClinicName, c.City
FROM healthcare.DoctorClinicAssignments a
JOIN healthcare.Doctors d ON d.DoctorID = a.DoctorID
JOIN healthcare.Clinics c ON c.ClinicID = a.ClinicID
WHERE a.IsPrimary = 1
ORDER BY d.DoctorName''',
         expect=lambda d: len(d) == 50),
    dict(level=B, sub='Diagnoses', title='Most common primary diagnoses',
         q='Rank 1 in `EncounterDiagnoses` is the primary diagnosis of an encounter. Count the encounters per primary '
           'diagnosis: `DiagnosisCode`, `Description`, `Encounters`, most frequent first.',
         sql='''SELECT d.DiagnosisCode, d.Description, COUNT(*) AS Encounters
FROM healthcare.EncounterDiagnoses ed
JOIN healthcare.Diagnoses d ON d.DiagnosisID = ed.DiagnosisID
WHERE ed.DiagnosisRank = 1
GROUP BY d.DiagnosisCode, d.Description
ORDER BY Encounters DESC, d.DiagnosisCode'''),

    # ------------------------------------------------------------------ Intermediate
    dict(level=I, sub='Coverage periods', title='Self-pay patients',
         q='Which patients have never had insurance coverage (no row in `PatientCoverages`)? Use `NOT EXISTS`. '
           'Return `PatientNumber` and `PatientName`.',
         sql='''SELECT p.PatientNumber, p.PatientName
FROM healthcare.Patients p
WHERE NOT EXISTS (SELECT 1 FROM healthcare.PatientCoverages c WHERE c.PatientID = p.PatientID)
ORDER BY p.PatientNumber''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='One-to-one details', title='Age bands on 2024-12-31',
         q='Compute each patient\'s age in whole years on 2024-12-31 (a birthday later in the year has not happened '
           'yet) and count the patients per band: `0-17`, `18-39`, `40-64`, `65+`.',
         sql='''WITH ages AS (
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
ORDER BY AgeBand''',
         note='DATEDIFF(year, ...) counts year boundaries, not birthdays: subtract one when the birthday falls after '
              'the reference date.'),
    dict(level=I, sub='Appointments', title='No-show rate per clinic',
         q='For each clinic with at least 10 appointments, return `ClinicName`, the number of appointments, the '
           'number of no-shows and the no-show rate in percent (one decimal). Highest rate first.',
         sql='''SELECT c.ClinicName, COUNT(*) AS Appointments,
       SUM(CASE WHEN a.AppointmentStatus = 'NoShow' THEN 1 ELSE 0 END) AS NoShows,
       CAST(100.0 * SUM(CASE WHEN a.AppointmentStatus = 'NoShow' THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,1))
           AS NoShowRatePct
FROM healthcare.Appointments a
JOIN healthcare.Clinics c ON c.ClinicID = a.ClinicID
GROUP BY c.ClinicName
HAVING COUNT(*) >= 10
ORDER BY NoShowRatePct DESC, c.ClinicName'''),
    dict(level=I, sub='Doctors and clinics', title='Doctors who cover two clinics',
         q='Which doctors work at more than one clinic? Return `DoctorName`, the number of clinics, and the clinic '
           'names in one column with the primary clinic first.',
         sql='''SELECT d.DoctorName, COUNT(*) AS Clinics,
       STRING_AGG(c.ClinicName, ' | ') WITHIN GROUP (ORDER BY CASE WHEN a.IsPrimary = 1 THEN 0 ELSE 1 END, c.ClinicName)
           AS ClinicNames
FROM healthcare.DoctorClinicAssignments a
JOIN healthcare.Doctors d ON d.DoctorID = a.DoctorID
JOIN healthcare.Clinics c ON c.ClinicID = a.ClinicID
GROUP BY d.DoctorName
HAVING COUNT(*) > 1
ORDER BY d.DoctorName'''),
    dict(level=I, sub='Appointments', title='Where encounters happen',
         q='An encounter takes place at the clinic of its `Completed` appointment. Count the encounters per clinic '
           '`Region` and give the total charge. Check that the counts add up to the number of encounters.',
         sql='''SELECT c.Region, COUNT(*) AS Encounters, SUM(e.Charge) AS TotalCharge
FROM healthcare.Encounters e
JOIN healthcare.Appointments a ON a.EncounterID = e.EncounterID AND a.AppointmentStatus = 'Completed'
JOIN healthcare.Clinics c ON c.ClinicID = a.ClinicID
GROUP BY c.Region
ORDER BY c.Region''',
         expect=lambda d: d['Encounters'].sum() == 240,
         note='The counts add up to 240, all encounters: each one has exactly one Completed appointment.'),
    dict(level=I, sub='Claims', title='Collection rate per payer',
         q='For `Paid` claims, return per payer: `PayerName`, the number of claims, total billed, total paid and the '
           'collection rate (paid / billed, in percent, one decimal). Claims reach the payer through the coverage. '
           'Lowest rate first.',
         sql='''SELECT p.PayerName, COUNT(*) AS Claims, SUM(cl.BilledAmount) AS Billed, SUM(cl.PaidAmount) AS Paid,
       CAST(100.0 * SUM(cl.PaidAmount) / SUM(cl.BilledAmount) AS decimal(5,1)) AS CollectionRatePct
FROM healthcare.Claims cl
JOIN healthcare.PatientCoverages c ON c.CoverageID = cl.CoverageID
JOIN healthcare.InsurancePayers p ON p.PayerID = c.PayerID
WHERE cl.ClaimStatus = 'Paid'
GROUP BY p.PayerName
ORDER BY CollectionRatePct, p.PayerName'''),
    dict(level=I, sub='Claims', title='Denial rate by payer type',
         q='Among adjudicated claims (`Paid` or `Denied`), what share was denied for Commercial and for Government '
           'payers? Return `PayerType`, adjudicated claims, denied claims and the denial rate in percent.',
         sql='''SELECT p.PayerType, COUNT(*) AS Adjudicated,
       SUM(CASE WHEN cl.ClaimStatus = 'Denied' THEN 1 ELSE 0 END) AS Denied,
       CAST(100.0 * SUM(CASE WHEN cl.ClaimStatus = 'Denied' THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,1)) AS DenialRatePct
FROM healthcare.Claims cl
JOIN healthcare.PatientCoverages c ON c.CoverageID = cl.CoverageID
JOIN healthcare.InsurancePayers p ON p.PayerID = c.PayerID
WHERE cl.ClaimStatus IN ('Paid', 'Denied')
GROUP BY p.PayerType
ORDER BY p.PayerType''',
         note='Leave Submitted claims out of the denominator: they have no outcome yet.'),
    dict(level=I, sub='Claims', title='Days to adjudicate',
         q='For adjudicated claims, compute the days from `SubmittedDate` to `AdjudicatedDate`. Per payer, return the '
           'claims, the average days (one decimal), and the fastest and slowest. Slowest average first.',
         sql='''SELECT p.PayerName, COUNT(*) AS Claims,
       CAST(AVG(1.0 * DATEDIFF(day, cl.SubmittedDate, cl.AdjudicatedDate)) AS decimal(5,1)) AS AvgDays,
       MIN(DATEDIFF(day, cl.SubmittedDate, cl.AdjudicatedDate)) AS MinDays,
       MAX(DATEDIFF(day, cl.SubmittedDate, cl.AdjudicatedDate)) AS MaxDays
FROM healthcare.Claims cl
JOIN healthcare.PatientCoverages c ON c.CoverageID = cl.CoverageID
JOIN healthcare.InsurancePayers p ON p.PayerID = c.PayerID
WHERE cl.AdjudicatedDate IS NOT NULL
GROUP BY p.PayerName
ORDER BY AvgDays DESC, p.PayerName'''),
    dict(level=I, sub='Vital signs', title='Encounters without vitals',
         q='Per `EncounterType` (A office visit, B follow-up, C telehealth), count the encounters, those with at '
           'least one `Vitals` row and those without. Which type never has vitals?',
         sql='''SELECT e.EncounterType, COUNT(*) AS Encounters,
       SUM(CASE WHEN EXISTS (SELECT 1 FROM healthcare.Vitals v WHERE v.EncounterID = e.EncounterID) THEN 1 ELSE 0 END)
           AS WithVitals,
       SUM(CASE WHEN NOT EXISTS (SELECT 1 FROM healthcare.Vitals v WHERE v.EncounterID = e.EncounterID) THEN 1 ELSE 0 END)
           AS WithoutVitals
FROM healthcare.Encounters e
GROUP BY e.EncounterType
ORDER BY e.EncounterType''',
         note='Telehealth (C) has no vitals by design. Joining to Vitals and counting would double-count encounters '
              'with two readings; EXISTS avoids that.'),
    dict(level=I, sub='Status history', title='Latest status matches the encounter',
         q='Find each encounter\'s latest status in `EncounterStatusHistory` (the row with the latest `ChangedAt`) '
           'and compare it with `Encounters.Status`. Return the encounters where they differ. How many are there?',
         sql='''WITH latest AS (
    SELECT EncounterID, ToStatus,
           ROW_NUMBER() OVER (PARTITION BY EncounterID ORDER BY ChangedAt DESC, StatusHistoryID DESC) AS rn
    FROM healthcare.EncounterStatusHistory
)
SELECT e.EncounterID, e.Status, l.ToStatus AS LatestHistoryStatus
FROM healthcare.Encounters e
JOIN latest l ON l.EncounterID = e.EncounterID AND l.rn = 1
WHERE l.ToStatus <> e.Status
ORDER BY e.EncounterID''',
         expect=lambda d: len(d) == 0,
         note='None: the history agrees with the current status. This is a standard reconciliation between a '
              'snapshot table and its event log.'),
    dict(level=I, sub='Diagnoses', title='Encounters by body system',
         q='Using each encounter\'s primary diagnosis (rank 1), count the encounters and the total charge per '
           '`BodySystem`.',
         sql='''SELECT d.BodySystem, COUNT(*) AS Encounters, SUM(e.Charge) AS TotalCharge
FROM healthcare.Encounters e
JOIN healthcare.EncounterDiagnoses ed ON ed.EncounterID = e.EncounterID AND ed.DiagnosisRank = 1
JOIN healthcare.Diagnoses d ON d.DiagnosisID = ed.DiagnosisID
GROUP BY d.BodySystem
ORDER BY Encounters DESC, d.BodySystem''',
         note="Joining all diagnoses instead of rank 1 would count an encounter's charge up to three times."),
    dict(level=I, sub='Diagnoses', title='Diagnoses per encounter',
         q='What is the average number of coded diagnoses per encounter, per `EncounterType`? Include encounters with '
           'no diagnosis, if any (two decimals).',
         sql='''WITH n AS (
    SELECT e.EncounterID, e.EncounterType, COUNT(ed.EncounterDiagnosisID) AS Diagnoses
    FROM healthcare.Encounters e
    LEFT JOIN healthcare.EncounterDiagnoses ed ON ed.EncounterID = e.EncounterID
    GROUP BY e.EncounterID, e.EncounterType
)
SELECT EncounterType, COUNT(*) AS Encounters, CAST(AVG(1.0 * Diagnoses) AS decimal(4,2)) AS AvgDiagnoses
FROM n
GROUP BY EncounterType
ORDER BY EncounterType'''),
    dict(level=I, sub='Coverage periods', title='Coverage on the encounter date',
         q='A coverage applies to an encounter when `StartDate <= EncounterDate` and (`EndDate` is NULL or '
           '`EndDate >= EncounterDate`). For `Closed` encounters, count how many had an active coverage and how many '
           'were self-pay.',
         sql='''SELECT CASE WHEN c.CoverageID IS NULL THEN 'Self-pay' ELSE 'Insured' END AS Coverage,
       COUNT(*) AS ClosedEncounters
FROM healthcare.Encounters e
LEFT JOIN healthcare.PatientCoverages c
       ON c.PatientID = e.PatientID AND c.StartDate <= e.EncounterDate
      AND (c.EndDate IS NULL OR c.EndDate >= e.EncounterDate)
WHERE e.Status = 'Closed'
GROUP BY CASE WHEN c.CoverageID IS NULL THEN 'Self-pay' ELSE 'Insured' END
ORDER BY Coverage''',
         expect=lambda d: d['ClosedEncounters'].sum() == 204,
         note='The date conditions belong in the ON clause of the LEFT JOIN; in WHERE they would remove the self-pay '
              'encounters. The total stays 204 because coverage periods never overlap.'),
    dict(level=I, sub='Addresses', title='Home and mailing side by side',
         q='For the patients with two addresses, show one row each: `PatientNumber`, the `Home` city and the '
           '`Mailing` city (conditional aggregation, not two joins).',
         sql='''SELECT p.PatientNumber,
       MAX(CASE WHEN a.AddressType = 'Home' THEN a.City END) AS HomeCity,
       MAX(CASE WHEN a.AddressType = 'Mailing' THEN a.City END) AS MailingCity
FROM healthcare.Patients p
JOIN healthcare.PatientAddresses a ON a.PatientID = p.PatientID
GROUP BY p.PatientNumber
HAVING COUNT(*) = 2
ORDER BY p.PatientNumber'''),
    dict(level=I, sub='Prescriptions', title='Encounters without a prescription and drug cost',
         q='The business asks for encounters **without** a prescription. Per `EncounterType` return the encounters, '
           'those without any prescription, that share in percent (one decimal), and the medication cost of the '
           'prescriptions written (`Quantity * UnitCost`, two decimals).',
         sql='''SELECT e.EncounterType, COUNT(*) AS Encounters,
       SUM(CASE WHEN rx.EncounterID IS NULL THEN 1 ELSE 0 END) AS WithoutPrescription,
       CAST(100.0 * SUM(CASE WHEN rx.EncounterID IS NULL THEN 1 ELSE 0 END) / COUNT(*) AS decimal(5,1)) AS WithoutPct,
       CAST(SUM(ISNULL(rx.DrugCost, 0)) AS decimal(12,2)) AS DrugCost
FROM healthcare.Encounters e
LEFT JOIN (SELECT p.EncounterID, SUM(p.Quantity * m.UnitCost) AS DrugCost
           FROM healthcare.Prescriptions p
           JOIN healthcare.Medications m ON m.MedicationID = p.MedicationID
           GROUP BY p.EncounterID) rx ON rx.EncounterID = e.EncounterID
GROUP BY e.EncounterType
ORDER BY e.EncounterType''',
         expect=lambda d: d['Encounters'].sum() == 240 and d['WithoutPrescription'].sum() == 76,
         note='Aggregate prescriptions to one row per encounter before the LEFT JOIN, so an encounter is never '
              'counted twice. LEFT JOIN plus IS NULL finds the encounters with no prescription.'),

    # ------------------------------------------------------------------ Advanced
    dict(level=A, sub='Claims', title='Claim arithmetic audit',
         q='The claim rules are: for `Paid` claims, `AllowedAmount = PaidAmount + PatientResponsibility`; for '
           '`Denied` claims the patient owes the full charge (`PatientResponsibility = BilledAmount`, `PaidAmount = 0`); '
           '`Submitted` claims have no allowed, paid or patient amounts yet. Write one query that returns every claim '
           'breaking a rule, with `ClaimNumber`, `ClaimStatus` and the name of the broken rule.',
         sql='''SELECT ClaimNumber, ClaimStatus, 'Paid: allowed <> paid + patient' AS BrokenRule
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
  AND (AllowedAmount IS NOT NULL OR PaidAmount IS NOT NULL OR PatientResponsibility IS NOT NULL)''',
         expect=lambda d: len(d) == 0,
         note='The answer is no rows. Students must still prove each branch can fire: change one value in a copy '
              'and rerun. Watch NULLs: a comparison with NULL is never true, which is why Submitted needs IS NOT NULL.'),
    dict(level=A, sub='Claims', title='Claim integrity across tables',
         q='Check that every claim (1) bills exactly the encounter\'s `Charge`, (2) uses a coverage of the same patient '
           'as the encounter, and (3) uses a coverage active on the encounter date. Return the failing claims and the '
           'check they fail (one row per failure).',
         sql='''WITH x AS (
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
WHERE StartDate > EncounterDate OR (EndDate IS NOT NULL AND EndDate < EncounterDate)''',
         expect=lambda d: len(d) == 0),
    dict(level=A, sub='Claims', title='Encounters missing a claim',
         q='Claims are created for `Closed` encounters of insured patients. List the Closed encounters that had an '
           'active coverage on the encounter date but have no claim, and the claims attached to encounters that are '
           'not Closed. Label each row with the problem.',
         sql='''SELECT e.EncounterID, 'Closed and insured, but no claim' AS Problem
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
ORDER BY EncounterID''',
         expect=lambda d: len(d) == 0),
    dict(level=A, sub='Status history', title='Time spent in each status',
         q='Using `LEAD` over the status history, compute how long each encounter stayed in `Pending` and in `Open` '
           '(minutes until the next status). Return the average hours (one decimal) per `EncounterType` for both '
           'steps.',
         sql='''WITH steps AS (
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
ORDER BY e.EncounterType''',
         note='The last step of an encounter has no next status (LEAD is NULL) and is left out. AVG of int minutes '
              'is truncated in SQL Server, so the minutes are multiplied by 1.0 first.'),
    dict(level=A, sub='Status history', title='Encounters closed within a day',
         q='For encounters that reached `Closed`, measure the hours from the first status row to the `Closed` row. '
           'What percentage closed within 24 hours, per `EncounterType`?',
         sql='''WITH span AS (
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
ORDER BY e.EncounterType'''),
    dict(level=A, sub='Coverage periods', title='Plan switches',
         q='Some patients changed insurer mid-year: the old coverage ends and a new one starts the next day. For '
           'each patient with more than one coverage, show `PatientNumber`, the old payer, the new payer, the old '
           '`EndDate` and the new `StartDate` (use `LAG` or a self-join).',
         sql='''WITH c AS (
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
ORDER BY p.PatientNumber'''),
    dict(level=A, sub='Coverage periods', title='Overlapping coverage periods',
         q='Two coverage periods of the same patient overlap when each starts before the other ends (an open '
           '`EndDate` means "still active"). Return every overlapping pair once (`CoverageID` of both). Then explain why '
           'an overlap would break the encounter-to-coverage join used in the claims questions.',
         sql='''SELECT a.PatientID, a.CoverageID AS CoverageA, b.CoverageID AS CoverageB
FROM healthcare.PatientCoverages a
JOIN healthcare.PatientCoverages b
  ON b.PatientID = a.PatientID AND a.CoverageID < b.CoverageID
 AND a.StartDate <= ISNULL(b.EndDate, CAST('9999-12-31' AS date))
 AND b.StartDate <= ISNULL(a.EndDate, CAST('9999-12-31' AS date))
ORDER BY a.PatientID''',
         expect=lambda d: len(d) == 0,
         note='No overlaps. With an overlap, an encounter date would match two coverages and the join would '
              'duplicate the encounter (and its charge).'),
    dict(level=A, sub='Claims', title='Monthly revenue cycle with a running total',
         q='Per month of `SubmittedDate` in 2024, return claims, billed, paid, patient responsibility and the billed '
           'amount still waiting (Submitted), plus a running total of paid across the year.',
         sql='''WITH m AS (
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
ORDER BY Month'''),
    dict(level=A, sub='Scorecards', title='Doctor scorecard without fan-out',
         q='One row per doctor: `DoctorName`, primary clinic, encounters, total charge, appointments, no-show rate '
           '(percent) and denied claims. Each measure comes from a different table: aggregate each one first, then '
           'join, so no total is multiplied.',
         sql='''WITH enc AS (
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
ORDER BY Encounters DESC, d.DoctorName''',
         expect=lambda d: len(d) == 50 and d['Encounters'].sum() == 240,
         note='Check: 50 doctors, encounters add up to 240. Joining Encounters and Appointments directly and counting '
              'would multiply both counts.'),
    dict(level=A, sub='Scorecards', title='Patient 360',
         q='One row per patient: `PatientNumber`, age on 2024-12-31, `Sex`, primary-address `State`, current payer '
           '(the coverage with no `EndDate`, else `Self-pay`), encounters, last encounter date, total billed on claims '
           'and total the patient owes (`PatientResponsibility`). Patients with no encounters still appear.',
         sql='''WITH enc AS (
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
ORDER BY p.PatientNumber''',
         expect=lambda d: len(d) == 100),
    dict(level=A, sub='Clinical', title='Hypertension follow-up',
         q='Find the patients with diagnosis `I10` (essential hypertension) at any rank on any encounter. For each, '
           'return `PatientNumber`, the number of encounters with vitals, the average systolic pressure across those '
           'readings (one decimal) and a flag `Uncontrolled` when the average is 140 or more.',
         sql='''WITH htn AS (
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
ORDER BY AvgSystolic DESC, p.PatientNumber'''),
    dict(level=A, sub='Clinical', title='Follow-up intervals',
         q='`ParentEncounterID` links a follow-up to an earlier encounter. For every follow-up, compute the days since '
           'its parent encounter. Return, per doctor of the follow-up, the follow-ups, average days (one decimal) and '
           'the longest gap.',
         sql='''SELECT d.DoctorName, COUNT(*) AS FollowUps,
       CAST(AVG(1.0 * DATEDIFF(day, parent.EncounterDate, child.EncounterDate)) AS decimal(6,1)) AS AvgDays,
       MAX(DATEDIFF(day, parent.EncounterDate, child.EncounterDate)) AS LongestGap
FROM healthcare.Encounters child
JOIN healthcare.Encounters parent ON parent.EncounterID = child.ParentEncounterID
JOIN healthcare.Doctors d ON d.DoctorID = child.DoctorID
GROUP BY d.DoctorName
ORDER BY FollowUps DESC, d.DoctorName'''),
    dict(level=A, sub='Appointments', title='Appointment to encounter start',
         q='For `Completed` appointments, how many minutes passed between `ScheduledAt` and the encounter\'s '
           '`StartedAt`? Return per `VisitMode` the average, minimum and maximum minutes.',
         sql='''SELECT a.VisitMode, COUNT(*) AS Completed,
       CAST(AVG(1.0 * DATEDIFF(minute, a.ScheduledAt, e.StartedAt)) AS decimal(6,1)) AS AvgMinutes,
       MIN(DATEDIFF(minute, a.ScheduledAt, e.StartedAt)) AS MinMinutes,
       MAX(DATEDIFF(minute, a.ScheduledAt, e.StartedAt)) AS MaxMinutes
FROM healthcare.Appointments a
JOIN healthcare.Encounters e ON e.EncounterID = a.EncounterID
WHERE a.AppointmentStatus = 'Completed'
GROUP BY a.VisitMode
ORDER BY a.VisitMode'''),
    dict(level=A, sub='Diagnoses', title='Top diagnoses within each body system',
         q='Count how often each diagnosis is coded (any rank). Within each `BodySystem`, rank the diagnoses with '
           '`DENSE_RANK` and return the top 2 per system (ties included).',
         sql='''WITH n AS (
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
ORDER BY BodySystem, Rnk, DiagnosisCode'''),
    dict(level=A, sub='Data quality', title='Data-quality sweep',
         q='Write one query that returns a row per check with the number of failing rows: (1) Completed appointments '
           'without an encounter, (2) encounters with more than one Completed appointment, (3) vitals on telehealth '
           'encounters, (4) patients without exactly one primary address, (5) patients without a demographics row, '
           '(6) encounters with no rank-1 diagnosis.',
         sql='''SELECT 'Completed appointment without encounter' AS CheckName, COUNT(*) AS Failures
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
                  AND ed.DiagnosisRank = 1)''',
         expect=lambda d: len(d) == 6 and d['Failures'].sum() == 0,
         note='Every check returns 0 on this data. In a pipeline these rows feed an alert: any non-zero count stops '
              'the load.'),

    # ------------------------------------------------------------------ Expert
    dict(level=E, sub='Reporting layer', title='An encounter fact view',
         q='''Create the view `healthcare.vw_EncounterFact` with **one row per encounter**: `EncounterID`,
`EncounterDate`, `EncounterType`, `Status`, `PatientID`, `DoctorID`, `ClinicID` (from the Completed appointment),
`PrimaryDiagnosisCode`, `HasVitals` (1 or 0), `ClaimStatus` (`No claim` when there is none), `Charge`, `PaidAmount`
and `PatientResponsibility`. Then query it: per clinic `Region` and `ClaimStatus`, the encounters and the total
charge.

Acceptance checks: the view has exactly 240 rows (one per encounter); the region query returns {rows} rows, and the
first one is: {first}.''',
         sql=['''CREATE VIEW healthcare.vw_EncounterFact AS
SELECT e.EncounterID, e.EncounterDate, e.EncounterType, e.Status, e.PatientID, e.DoctorID, a.ClinicID,
       d.DiagnosisCode AS PrimaryDiagnosisCode,
       CASE WHEN EXISTS (SELECT 1 FROM healthcare.Vitals v WHERE v.EncounterID = e.EncounterID) THEN 1 ELSE 0 END
           AS HasVitals,
       ISNULL(cl.ClaimStatus, 'No claim') AS ClaimStatus, e.Charge, cl.PaidAmount, cl.PatientResponsibility
FROM healthcare.Encounters e
LEFT JOIN healthcare.Appointments a ON a.EncounterID = e.EncounterID AND a.AppointmentStatus = 'Completed'
LEFT JOIN healthcare.EncounterDiagnoses ed ON ed.EncounterID = e.EncounterID AND ed.DiagnosisRank = 1
LEFT JOIN healthcare.Diagnoses d ON d.DiagnosisID = ed.DiagnosisID
LEFT JOIN healthcare.Claims cl ON cl.EncounterID = e.EncounterID''',
              '''SELECT c.Region, f.ClaimStatus, COUNT(*) AS Encounters, SUM(f.Charge) AS TotalCharge,
       (SELECT COUNT(*) FROM healthcare.vw_EncounterFact) AS ViewRows
FROM healthcare.vw_EncounterFact f
JOIN healthcare.Clinics c ON c.ClinicID = f.ClinicID
GROUP BY c.Region, f.ClaimStatus
ORDER BY c.Region, f.ClaimStatus'''],
         expect=lambda d: (d['ViewRows'] == 240).all() and d['Encounters'].sum() == 240,
         note='Every join must be at most one row per encounter: one Completed appointment, one rank-1 diagnosis, '
              'at most one claim, and vitals only through EXISTS. ViewRows is in the result to prove the grain. In '
              'SQL Server, CREATE VIEW must be the only statement in its batch (GO before the SELECT).'),
    dict(level=E, sub='Revenue cycle', title='Payer mix by quarter',
         q='''For each quarter of 2024, split the charges of **Closed** encounters by payer type, using the coverage
active on the encounter date: `Commercial`, `Government` or `Self-pay` (no active coverage). Return `Quarter`,
`PayerType`, `Encounters`, `Charge` and the share of the quarter's charge in percent (one decimal). The shares of each
quarter must add up to 100.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH x AS (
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
ORDER BY Quarter, PayerType''',
         expect=lambda d: (d.groupby('Quarter')['SharePct'].sum().astype(float).sub(100).abs() <= 0.3).all(),
         note='Rounded shares can add up to 99.9 or 100.1; say so when presenting.'),
    dict(level=E, sub='Revenue cycle', title='Accounts receivable aging',
         q='''As of 2024-12-31, the money still to come in is (a) the billed amount of `Submitted` claims (from the
payer) and (b) the `PatientResponsibility` of Paid and Denied claims (from the patient; assume none of it is paid
yet). Age each amount from `SubmittedDate` (payer) or `AdjudicatedDate` (patient) into buckets `0-30`, `31-60`,
`61-90` and `90+` days, and return `Owner` (Payer or Patient), `Bucket`, `Items` and `Amount`.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH ar AS (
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
ORDER BY Owner, Bucket'''),
    dict(level=E, sub='Operations', title='Closing SLA by clinic',
         q='''The target is to close an encounter within 48 hours of its first status row. For each clinic (where the
Completed appointment took place), return `ClinicName`, closed encounters, those that breached the SLA, the breach
rate in percent (one decimal) and the slowest close in hours (one decimal). Only clinics with at least one closed
encounter; highest breach rate first, then clinic name.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH span AS (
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
ORDER BY BreachRatePct DESC, c.ClinicName'''),
    dict(level=E, sub='Revenue cycle', title='Appointment-to-cash funnel by region',
         q='''Follow every appointment through the business, per clinic `Region`: appointments booked, appointments
completed (they became an encounter), encounters `Closed`, closed encounters with a claim, claims `Paid`, and the paid
amount. Add two conversion rates in percent (one decimal): completed / booked and paid / claimed. Regions in name order.
Each count must be computed at its own grain, so no stage is multiplied by another.

Acceptance checks: {rows} rows, and the booked appointments add up to 315; the first row is {first}.''',
         sql='''WITH stages AS (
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
ORDER BY Region''',
         expect=lambda d: d['Booked'].sum() == 315 and d['Completed'].sum() == 240 and d['Claimed'].sum() == 181,
         note='One row per appointment is the safe grain: each appointment has at most one encounter and each '
              'encounter at most one claim, so the LEFT JOINs never add rows. Check the totals against the tables: '
              '315 appointments, 240 encounters, 181 claims.'),
]
