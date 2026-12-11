# 59 · Full Source System (all 17 tables)

[All topics](README.md) · [Practice data](FULL_DATA_GUIDE.md)

These questions use the whole AmeriMed source system instead of the small teaching dataset: clinics and where doctors work, patient demographics and addresses, insurance payers and coverage periods, appointments, coded diagnoses, vital signs, insurance claims and the encounter status history, 2,831 rows in all. This is the data a healthcare data engineer works with: you join tables through dict indexes, parse dates, match coverage periods to encounter dates, check business rules and build report-ready outputs. Use only the standard library.

Rules the data follows (the questions rely on them):

- Every encounter has exactly one `Completed` appointment (that is where it happened); NoShow and Cancelled appointments have no encounter.
- The coverage that applies to an encounter is the one **active on the encounter date** (`start_date <= date` and `end_date` is None or `>= date`). Some patients switched plan on 2024-07-01; patients with no active coverage are self-pay.
- Claims exist only for Closed encounters of insured patients. Paid: `allowed = paid + patient_responsibility`. Denied: the patient owes the full charge. Submitted: not adjudicated yet.
- Status history runs Pending -> Open -> Closed; the latest row matches the encounter's status.
- Telehealth encounters (type C) have no vital signs.

Put [amerimed_full.py](amerimed_full.py) in the same folder as your answer file and start with `from amerimed_full import *`. It holds all 17 tables of the AmeriMed source system (PATIENTS, ENCOUNTERS, APPOINTMENTS, CLAIMS, PATIENT_COVERAGES, VITALS, ENCOUNTER_STATUS_HISTORY and more); the [full data guide](FULL_DATA_GUIDE.md) lists every column and how the tables join.

## Beginner

### FULL-B01 · Exploring the tables

Import the module and print every table name with its row count, largest table first. Use
`vars(amerimed_full)` and keep only the names that are upper-case and hold a list.

### FULL-B02 · Lookups by key

Build a dict `clinic_by_id` from CLINICS (clinic_id -> row) and use it to print the name, city and state of
clinics 1, 12 and 25.

### FULL-B03 · Reference data

Count the clinics per region with `collections.Counter` and print them largest first.

### FULL-B04 · Reference data

Group INSURANCE_PAYERS by `payer_type` into a dict of sorted name lists, e.g.
`{"Commercial": [...], "Government": [...]}`, and print it.

### FULL-B05 · One-to-one details

PATIENT_DEMOGRAPHICS has one row per patient (same `patient_id`). Join it to PATIENTS through a dict and print
how many patients were born before 1960, then the names and birth dates of the first five (oldest first).

### FULL-B06 · Addresses

Every patient has exactly one address with `is_primary` True. Build `home = {patient_id: "City, ST"}` from the
primary addresses and print it for patients 1, 2 and 3. Also print how many patients have a Mailing address.

### FULL-B07 · Appointments

Count APPOINTMENTS by `appointment_status` and print each status with its count and percentage (1 decimal).

### FULL-B08 · Claims

For each `claim_status` in CLAIMS print the number of claims and the total billed amount (2 decimals).

### FULL-B09 · Vital signs

Print the minimum and maximum of `systolic_bp`, `diastolic_bp`, `heart_rate` and `temperature_c` in VITALS.

### FULL-B10 · Coverage periods

A coverage is current when its `end_date` is None. Count the current coverages per payer **name** (join
PATIENT_COVERAGES to INSURANCE_PAYERS through `payer_id`), largest first.

### FULL-B11 · Doctors and clinics

Using DOCTOR_CLINIC_ASSIGNMENTS (`is_primary` True), build `{doctor_name: primary clinic name}` and print the
first five doctors by `doctor_id`.

### FULL-B12 · Diagnoses

Find the three most common **primary** diagnoses (`diagnosis_rank` 1 in ENCOUNTER_DIAGNOSES). Print the code,
the description (from DIAGNOSES) and the count.

### FULL-B13 · Dates and times

`scheduled_at` in APPOINTMENTS is an ISO timestamp string. Parse it with `datetime.fromisoformat` and count the
appointments per weekday name (Monday first).

### FULL-B14 · Code lookups

`encounter_type` is a code: A = office visit, B = follow-up, C = telehealth. Map the codes to labels with a dict and
print the number of encounters and the average charge (2 decimals) per label.

### FULL-B15 · Status history

Count the rows of ENCOUNTER_STATUS_HISTORY per `(from_status, to_status)` pair. How many encounters reached each
status?

## Intermediate

### FULL-I01 · Coverage periods

Which patients have **no coverage row at all** (self-pay)? Use set arithmetic on the patient ids and print the
count and the sorted names.

### FULL-I02 · Dates and times

Write `age_on(dob, day)` that returns the age in whole years (subtract one if the birthday has not happened yet that
year). Count the patients per age band on 2024-12-31: `<18`, `18-39`, `40-64`, `65+`.

### FULL-I03 · Appointments

No-show rate per clinic = NoShow / (Completed + NoShow); cancelled appointments do not count. Print the five
clinics with the highest rate (1 decimal), with the number of NoShows.

### FULL-I04 · Doctors and clinics

Using `collections.defaultdict(list)`, list the doctors who work at **more than one** clinic, with their clinic
codes (primary clinic first). Print how many there are and the first five.

### FULL-I05 · Claims

A claim reaches its payer through its coverage (CLAIMS.coverage_id -> PATIENT_COVERAGES.payer_id ->
INSURANCE_PAYERS). For each payer print claims, billed, paid and the collection rate paid / billed in percent
(1 decimal), best rate first. Careful: Submitted claims have no `paid_amount` yet (None).

### FULL-I06 · Claims

Denial rate by payer **type**: among adjudicated claims (Paid or Denied, not Submitted), the share that was
Denied. Print the type, adjudicated claims, denials and the rate (1 decimal).

### FULL-I07 · Dates and times

Days to adjudicate = `adjudicated_date - submitted_date`. Using the `statistics` module, print the count, mean
(1 decimal), median and maximum for Paid claims and for Denied claims. Submitted claims have no adjudication date.

### FULL-I08 · Vital signs

Which encounters have no VITALS row? Count them per `encounter_type` and confirm the rule that only telehealth
(C) encounters lack vitals.

### FULL-I09 · Status history

For each encounter take the **latest** status-history row (largest `changed_at`) and compare its `to_status` with
the encounter's `status`. Print how many encounters were checked and how many disagree.

### FULL-I10 · Diagnoses

Count the **distinct encounters** per diagnosis `body_system` (an encounter with two respiratory codes counts once
for Respiratory). Print largest first.

### FULL-I11 · Coverage periods

Write `coverage_on(patient_id, day)` that returns the coverage row active on `day` (ISO string), or None. Build
an index `{patient_id: [coverages]}` once, not a scan per call. Count the encounters by payer type using the
coverage on the **encounter date** (`Self-pay` when None).

### FULL-I12 · Addresses

For the patients who have a Mailing address, build `{patient_name: {"Home": "City, ST", "Mailing": "City, ST"}}`
and print the first three. How many of them receive mail in a different state from their home?

### FULL-I13 · Appointments

Print a month-by-status table of appointment volume for 2024: one line per month (`2024-01` ...) with the counts of
Completed, NoShow and Cancelled.

### FULL-I14 · Files

Write the clinic directory (code, name, city, state, region; ordered by region then name) to `clinics.csv` with
`csv.DictWriter`, read it back with `csv.DictReader` and print the row count and the first row.

### FULL-I15 · Prescriptions

The business asks for encounters **without** a prescription. Count them per encounter type label (A office visit,
B follow-up, C telehealth) and as a share of that type's encounters (1 decimal). Then use MEDICATIONS: print the
drug cost (`quantity * unit_cost`, 2 decimals) per type, and the number of catalog medications that were **never**
prescribed.

## Advanced

### FULL-A01 · Data validation

Audit the claim arithmetic with a list of **rule functions**, each taking a claim and returning an error message
or None:

- Paid: `allowed_amount == paid_amount + patient_responsibility` (to the cent) and both dates present;
- Denied: `paid_amount == 0` and `patient_responsibility == billed_amount`;
- Submitted: no `adjudicated_date`;
- every claim: `submitted_date <= adjudicated_date` when adjudicated.

Print the number of claims checked and every violation (there should be none). Then prove the rules work on two
broken copies of real claims.

### FULL-A02 · Referential integrity

Check every claim against the other tables:

1. `billed_amount` equals the encounter's `charge`;
2. the encounter is `Closed`;
3. the claim's coverage belongs to the **same patient** as the encounter;
4. the coverage was active on the encounter date.

Report the failures per rule in a dict (all should be 0) and the number of claims checked.

### FULL-A03 · Reconciliation

Reconcile encounters with claims: every **Closed** encounter of a patient who was insured on the encounter date
should have exactly one claim. Count Closed encounters split into insured-with-claim, insured-without-claim and
self-pay, and list any encounter with more than one claim.

### FULL-A04 · Status history

How long does an encounter spend in each status? Sort each encounter's history by `changed_at`, pair consecutive
rows with `itertools.pairwise`, and compute the hours spent in Pending (until Open) and in Open (until Closed).
Print the count, average and maximum hours (1 decimal) for each status.

### FULL-A05 · Coverage periods

Find the patients who **switched plan**: more than one coverage row. For each, print the patient name, the old and
new payer names and the switch date (the new coverage's `start_date`), ordered by name.

### FULL-A06 · Interval logic

Write `overlaps(a, b)` for two coverage periods (open-ended when `end_date` is None) and use it to check that no
patient has two coverages active on the same day. Prove the function with three hand-made cases: touching periods,
an open-ended period and a gap.

### FULL-A07 · Running totals

Monthly cash: group the `paid_amount` of Paid claims by **adjudication month** and print each month with the
amount and a running total (`itertools.accumulate`).

### FULL-A08 · Avoiding fan-out

Build a doctor scorecard: encounters, total charge, coded diagnoses, prescriptions and paid claims. An encounter has
one to three diagnoses, so count each measure from its own table: never add the charge once per diagnosis row. Print
the top five doctors by total charge. Then show the wrong grand total you get by summing the charge over the
encounter-diagnosis rows (what a join of ENCOUNTERS and ENCOUNTER_DIAGNOSES would give).

### FULL-A09 · Nested JSON

Write `patient_360(patient_id)` that returns a nested dict: name, number, region, demographics, primary address,
coverages (payer name, start, end), and an `encounters` summary (count, first and last date, total charge, claims by
status). Print it for patient 28 with `json.dumps(..., indent=2)`.

### FULL-A10 · Clinical logic

Hypertension follow-up: find the patients with an `I10` (essential hypertension) diagnosis on any encounter. For each,
take their **latest** vitals reading (by `recorded_at`, across all their encounters) and flag it `uncontrolled` when
systolic >= 140 or diastolic >= 90. Print the count per flag and the uncontrolled patients.

### FULL-A11 · Funnels

Appointment-to-cash funnel per clinic region: appointments booked, completed (became an encounter), encounters
Closed, claimed, claims Paid and the paid amount, plus completed / booked and paid / claimed in percent (1 decimal).
Walk the chain appointment -> encounter -> claim with dict lookups so that each appointment is counted once. Check
the totals against the tables (315 appointments, 240 encounters, 181 claims).

### FULL-A12 · Dates and times

Waiting time: for each Completed appointment, the minutes between `scheduled_at` and the encounter's `started_at`.
Print the average, the median and the share of encounters that started more than 15 minutes late, per visit mode.

### FULL-A13 · Ranking with ties

Within each body system, find the diagnosis (or diagnoses, on a tie) used on the most encounters (any rank). Print
the body system, the code(s) and the count.

### FULL-A14 · Data validation

Write a small data-quality framework: a dict `{rule name: function returning the list of offending keys}` and a
runner that prints each rule with its count and up to three examples. Include at least:

- every foreign key resolves (encounter -> patient, doctor; appointment -> clinic; claim -> coverage);
- exactly one primary address per patient and one primary clinic per doctor;
- PATIENT_DEMOGRAPHICS is 1:1 with PATIENTS;
- a doctor's appointment is at one of that doctor's clinics;
- no telehealth encounter has vitals.

### FULL-A15 · Dataclasses

Convert ENCOUNTERS into frozen, slotted dataclasses with real types: `date` for `encounter_date`, `datetime` for
`started_at`, `Decimal` for `charge` (convert through `str` to avoid float noise). Add a `label` property for the
encounter type. Build an index `{patient_id: [Encounter, ...]}` sorted by date and print patient 1's encounters.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### FULL-E01 · Reporting layer: an encounter fact table

Build `encounter_facts()` returning **one dict per encounter** with: `encounter_id`, `encounter_date`, `label`
(office visit, follow-up, telehealth), `status`, `patient_id`, `doctor_id`, `clinic_id` and `region` (from the
Completed appointment's clinic), `payer_type` (coverage active on the encounter date, else `Self-pay`),
`primary_dx` (rank-1 code, or None), `prescriptions` (count), `has_vitals` (bool), `claim_status` (`No claim` when
there is none), `charge` and `paid` (0.0 without a claim or while the claim is Submitted). Build every lookup **once** (dicts), never scan a table
inside the loop. Write the facts to `encounter_facts.csv` and read them back.

Traps: a patient can have two coverages (pick the one active on the date); an encounter can have up to three
diagnoses (take rank 1 only); prescriptions and vitals must not multiply rows.

Acceptance checks:

```python
import csv
facts = encounter_facts()
assert len(facts) == 240 and len({f["encounter_id"] for f in facts}) == 240
assert round(sum(f["charge"] for f in facts), 2) == round(sum(e["charge"] for e in ENCOUNTERS), 2)
assert sum(f["prescriptions"] for f in facts) == 164
assert sum(f["has_vitals"] for f in facts) == 219
assert sum(f["claim_status"] == "No claim" for f in facts) == 59
assert sum(f["payer_type"] == "Self-pay" for f in facts) == 25
assert len(list(csv.DictReader(open("encounter_facts.csv", newline="")))) == 240
```

### FULL-E02 · Revenue cycle: payer mix by quarter

For each quarter of 2024, split the charge of **Closed** encounters by payer type (coverage active on the encounter
date: Commercial, Government or Self-pay). Return `{quarter: {payer_type: {"encounters": n, "charge": x,
"share": pct}}}`. Shares are percentages with one decimal that must add up to **exactly 100.0** in every quarter:
round with the **largest-remainder method** (round everything down to 0.1, then give the missing tenths to the
largest remainders). Use `Decimal` for the money.

Acceptance checks:

```python
mix = payer_mix()
assert sorted(mix) == [1, 2, 3, 4]
assert all(sum(t["share"] for t in q.values()) == Decimal("100.0") for q in mix.values())
assert mix[1]["Commercial"]["charge"] == Decimal("5401") and mix[1]["Self-pay"]["encounters"] == 5
assert largest_remainder([Decimal(1), Decimal(1), Decimal(1)]) == [Decimal("33.4"), Decimal("33.3"), Decimal("33.3")]
assert sum(q[t]["encounters"] for q in mix.values() for t in q) == 204
```

### FULL-E03 · Revenue cycle: accounts receivable aging

Write `ar_aging(as_of)` (`as_of` is a `date`). Money still to come in is (a) the `billed_amount` of `Submitted`
claims, owed by the **Payer** and aged from `submitted_date`, and (b) the `patient_responsibility` of Paid and Denied
claims when it is above 0, owed by the **Patient** and aged from `adjudicated_date` (assume patients have paid
nothing yet). Only count items that already existed on `as_of` (dated on or before it). Return
`{(owner, bucket): {"items": n, "amount": x}}` with buckets `0-30`, `31-60`, `61-90`, `90+` days; leave out empty
buckets. Then print it as an aligned table with a total line.

Acceptance checks:

```python
from datetime import date
ar = ar_aging(date(2024, 12, 31))
assert ar[("Payer", "90+")] == {"items": 13, "amount": 2096.0}
assert ar[("Patient", "31-60")]["items"] == 14 and ("Payer", "0-30") not in ar
assert sum(v["items"] for v in ar.values()) == 164
mid = ar_aging(date(2024, 6, 30))
assert all(k[1] in ("0-30", "31-60", "61-90", "90+") for k in mid)
assert sum(v["items"] for v in mid.values()) < 164
```

### FULL-E04 · Operations: closing SLA monitor

Write a class `SlaMonitor(hours)` for the rule "an encounter must be Closed within N hours of its first status row".
`monitor.report()` returns one dict per clinic (the clinic of the Completed appointment) with `clinic`, `closed`,
`breaches`, `breach_pct` (1 decimal) and `slowest_hours` (1 decimal), highest breach rate first, then clinic name.
`monitor.open_items(as_of)` returns the encounters **not yet Closed** at the timestamp `as_of` whose age is already
over the limit (oldest first). Parse each timestamp once.

Traps: history rows are not stored in time order; Open and Pending encounters have no Closed row.

Acceptance checks:

```python
from datetime import datetime
m48 = SlaMonitor(48)
report = m48.report()
assert sum(r["closed"] for r in report) == 204 and sum(r["breaches"] for r in report) == 52
assert report == sorted(report, key=lambda r: (-r["breach_pct"], r["clinic"]))
assert sum(r["breaches"] for r in SlaMonitor(72).report()) == 0
late = m48.open_items(datetime(2024, 12, 31, 23, 59))
assert all(item["age_hours"] > 48 for item in late) and len(late) == 35
```

### FULL-E05 · Event replay: status as of any moment

Treat ENCOUNTER_STATUS_HISTORY as an event stream. Write a generator `events()` that yields the rows in `changed_at`
order (ties broken by `status_history_id`), and a class `EncounterStates` that applies them one at a time with a
**state machine**: `None -> Pending -> Open -> Closed` are the only legal moves; anything else raises `ValueError`
with the encounter id. Add `as_of(timestamp)` that replays the stream up to that moment and returns a `Counter` of
statuses, and use it for the end of each quarter of 2024.

Acceptance checks:

```python
s = EncounterStates()
for ev in events():
    s.apply(ev)
assert s.counts() == Counter({"Closed": 204, "Open": 24, "Pending": 12})
assert all(s.state[e["encounter_id"]] == e["status"] for e in ENCOUNTERS)
q = [EncounterStates.as_of(f"2024-{m}-{d}T23:59:59") for m, d in (("03", 31), ("06", 30), ("09", 30), ("12", 31))]
assert [sum(c.values()) for c in q] == sorted(sum(c.values()) for c in q) and sum(q[-1].values()) == 240
try:
    EncounterStates().apply({"encounter_id": 1, "from_status": None, "to_status": "Closed", "changed_at": "x"})
    raise AssertionError("illegal move accepted")
except ValueError as err:
    assert "1" in str(err)
```
