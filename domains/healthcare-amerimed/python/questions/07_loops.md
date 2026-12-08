# 07 · Iterative Loops

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/iterative-loops](https://github.com/tinitiateprime/python/tree/main/python-core-language/iterative-loops)

Subtopics: for loops, while loops, nested loops, looping through range, break, continue, pass, looping through dictionaries and looping with an index.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### LOOP-B01 · for loop

Loop over `["ICU", "ER", "Pediatrics", "Oncology"]` and print each ward.

### LOOP-B02 · for loop

Loop over `PROVIDERS` and print `name - specialty` for each.

### LOOP-B03 · Looping through range

Print room numbers 101 to 110 using `range`.

### LOOP-B04 · Looping through range

Print medication times every 6 hours over a day starting at 0 (`0, 6, 12, 18`) using `range` with a step.

### LOOP-B05 · while loop

A patient has 5 doses left. Use a `while` loop to print `Dose taken, N left` until no doses remain.

### LOOP-B06 · while loop

A waiting room has 12 patients and 3 are seen every 15 minutes. Use `while` to count how many minutes until it is empty.

### LOOP-B07 · break

Loop through `PATIENTS` and stop (`break`) when you find the first patient from `"CA"`. Print that name.

### LOOP-B08 · continue

Print all encounter ids from `ENCOUNTERS` except those with status `"Open"` (use `continue`).

### LOOP-B09 · pass

Write a loop over the claims where Denied claims are "not implemented yet": use `pass` for them and print the others.

### LOOP-B10 · Looping through dictionary

Loop through `ICD10_CODES` with `.items()` and print `code: description`.

### LOOP-B11 · Looping through index

Print a numbered list of patient names starting at 1 using `enumerate(..., start=1)`.

### LOOP-B12 · for loop

Sum all the `billed` amounts in `CLAIMS` with a `for` loop and an accumulator variable (no `sum()`).

### LOOP-B13 · for loop

Loop over the characters of the claim id `"C-5003"` and print only the digits.

### LOOP-B14 · Nested loops

Print a schedule grid: for each day in `["Mon", "Tue"]` and each slot in `["09:00", "11:00", "14:00"]` print `day slot`.

### LOOP-B15 · Looping through range

Count down from 10 to 1 using `range(10, 0, -1)` and then print `Surgery starts`.

## Intermediate

### LOOP-I01 · for loop

Find the maximum and minimum encounter charge with a single loop (skip None, no `max/min`). Print the encounter ids too.

### LOOP-I02 · Looping through dictionary

Count encounters per patient into a dict with a loop, then loop over the dict sorted by count (descending) and print it.

### LOOP-I03 · while loop

Simulate an IV drip: 1000 ml bag, 125 ml/hour. Loop hour by hour printing remaining volume; alert when below 250 ml and stop
when empty.

### LOOP-I04 · Nested loops

Join `ENCOUNTERS` and `PROVIDERS` with nested loops (no dicts) and print `encounter_id provider_name`.

### LOOP-I05 · for-else

Use `for ... else`: search `PATIENTS` for patient id 999; if not found (loop ends without `break`) print `Not found`. Do the
same for 105.

### LOOP-I06 · Looping through index

Loop through `VITALS` with `enumerate` and print readings where systolic increased compared with the previous row of the
same patient. Use the index to look back.

### LOOP-I07 · zip

Loop over two parallel lists at the same time with `zip`: `drugs = ["Metformin", "Lisinopril", "Warfarin"]` and
`doses = [500, 10, 5]`. Print `drug: dose mg`.

### LOOP-I08 · while loop

Validate input in a loop: given the simulated entries `["abc", "-3", "250", "72"]`, keep reading (with `input()`) until a
heart rate between 30 and 220 is entered. Print each rejection reason.

### LOOP-I09 · Nested loops

Print a multiplication-style dosage table: rows are weights 50-90 kg (step 10), columns are mg/kg doses 5, 10, 15;
each cell is the total mg.

### LOOP-I10 · continue

Process `INTAKE_LINES`: skip blank or malformed lines (`continue`), stop processing at a line equal to `"END"` (`break`),
and count good lines. Append `"END"` and an extra line to a copy of the list to test.

### LOOP-I11 · Looping through dictionary

Build a nested dict `{payer: {"billed": x, "paid": y}}` from CLAIMS with a loop, then loop over it to print each payer's
collection rate.

### LOOP-I12 · Looping through range

Use `range(len(...))` to compare each encounter with the next one and print the number of days between consecutive
encounters (ENCOUNTERS is sorted by date).

### LOOP-I13 · Nested loops

Find all pairs of patients living in the same state (each pair once) with nested `range` loops.

### LOOP-I14 · for loop

Compute a running total of charges by date (cumulative revenue) and print each date with its cumulative total (None = 0).

### LOOP-I15 · while loop

Use a while loop to find how many months it takes to pay off a $2,100 bill with $150 monthly payments and 1% monthly
interest on the remaining balance. Print the months and total paid.

## Advanced

### LOOP-A01 · Nested loops

Build an appointment scheduler: providers 1-4, slots 09:00-12:00 every 30 min. Book a list of requests
`(patient_id, provider_id, preferred_slot)`; if the slot is taken, give the next free slot that day for that provider, or
report `no slot`. Print the final schedule.

### LOOP-A02 · while loop

Simulate an ER queue minute by minute for 60 minutes: arrivals given as `{minute: [(patient, esi)]}`, 2 doctors, each visit
takes `esi * 10` minutes; lower ESI is seen first, ties by arrival. Print when each patient starts and finishes.

### LOOP-A03 · Looping through dictionary

Detect dictionary-changed-during-iteration errors: try to delete Denied claims from a dict while iterating it (catch the
RuntimeError), then show two correct ways (iterate over `list(d)` and build a new dict).

### LOOP-A04 · Nested loops

Break out of two nested loops cleanly: search a 2-D bed map `[["101A","free"],...]` organised by floor for the first free
ICU bed. Show three techniques: a flag variable, a function with `return`, and `for/else` + `continue/break`.

### LOOP-A05 · while loop

Implement binary search with a `while` loop on the sorted list of all encounter charges (None removed) to find whether
2100.0 and 999.0 exist. Print the number of iterations used.

### LOOP-A06 · for loop

Group consecutive vitals readings of the same patient (VITALS is in date order, not patient order) using
`itertools.groupby` after sorting by patient. Print each patient with their systolic trend as `128 -> 135`.

### LOOP-A07 · Looping through range

Generate a 4-week medication calendar starting 2024-03-04 (Monday) for a drug taken every other day, as a printed grid with
Mon-Sun columns where dose days are `X` and others `.`.

### LOOP-A08 · Nested loops

Compute a "co-prescription" matrix: for every pair of drugs, how many patients take both. Print the matrix with drug names as
row/column labels (use nested loops over a sorted drug list).

### LOOP-A09 · while loop

Retry with exponential backoff: simulate a claims API that fails the first 3 calls (use an iterator of results). Loop with
`while`, doubling the wait (0.1, 0.2, 0.4 ... simulated, no real sleep) up to 5 attempts. Print the attempt log.

### LOOP-A10 · Looping through index

Find the longest streak of consecutive months with at least one Emergency encounter, and the 3-encounter moving average
of charges (ignore None by using the last known value). Use index-based loops.

### LOOP-A11 · for loop

Write a loop-based "pivot": print a table with patients as rows and encounter types as columns, each cell the total
charge (None = 0). Include row and column totals.

### LOOP-A12 · while loop

Process a work queue where items can create new work: start with claims needing review; a Denied claim generates an
"appeal" task, an appeal generates a "letter" task. Use `collections.deque` and `while queue:`; print the processing order.

### LOOP-A13 · for loop

Use `itertools.product`, `combinations` and `permutations` to (a) list all provider/day combinations for Mon-Wed,
(b) count possible 2-nurse teams from 5 nurses, (c) count ordered 3-step rounds through ICU, ER, Ward, Lab.

### LOOP-A14 · Nested loops

Detect overlapping shifts: given shifts `[(nurse, start_hour, end_hour)]` (end may be past midnight, e.g. 22 -> 6), print
every pair of shifts for the same nurse that overlap. Normalise overnight shifts by adding 24 to the end.

### LOOP-A15 · pass

Explain `pass` vs `...` vs `continue`: write three loops over claims that differ only in those statements followed by a
print, and show that `pass`/`...` fall through to the print while `continue` skips it.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### LOOP-E01 · while loops

Simulate an ER waiting room minute by minute with a `while` loop. `simulate(arrivals, doctors)` takes a list of
`(arrival_minute, patient_id, treatment_minutes)` sorted by arrival and a number of doctors. Each minute: free doctors
whose patient is done, then admit waiting patients in arrival order. Return `{patient_id: wait_minutes}` and the
minute the last patient leaves. The loop must stop as soon as everyone is treated.

Acceptance checks:

```python
arrivals = [(0, 101, 30), (5, 102, 10), (6, 103, 20), (10, 104, 5), (40, 105, 5)]
waits, end = simulate(arrivals, 2)
assert waits == {101: 0, 102: 0, 103: 9, 104: 20, 105: 0} and end == 45
waits1, end1 = simulate(arrivals, 1)
assert waits1 == {101: 0, 102: 25, 103: 34, 104: 50, 105: 25} and end1 == 70
assert simulate([], 3) == ({}, 0)
```

### LOOP-E02 · Nested loops with break and else

Assign each PRESCRIPTIONS row a pharmacist. Pharmacists `{"Ann": 3, "Ben": 2, "Cy": 2}` can each take that many
prescriptions, and nobody may verify a drug on their own `conflicts` list (`{"Ann": {"Warfarin"}, "Ben": {"Lisinopril"}}`).
Use nested `for` loops with `break` and a `for ... else` to report prescriptions nobody can take.
Assign greedily in rx order, trying pharmacists in the given order.

Acceptance checks:

```python
from amerimed import PRESCRIPTIONS
plan, unassigned = assign(PRESCRIPTIONS, {"Ann": 3, "Ben": 2, "Cy": 2}, {"Ann": {"Warfarin"}, "Ben": {"Lisinopril"}})
assert plan == {9001: "Ann", 9002: "Ann", 9003: "Ann", 9004: "Ben", 9005: "Ben", 9006: "Cy", 9007: "Cy"}
assert unassigned == []
plan2, un2 = assign(PRESCRIPTIONS, {"Ann": 1, "Ben": 5}, {"Ben": {"Lisinopril", "Warfarin"}})
assert un2 == [9003, 9005, 9007]
```

### LOOP-E03 · Looping through dictionaries

Write `group_totals(rows, keys, value)` that groups any list of dicts by one **or more** key fields and totals a value
field, skipping `None` values but still counting the row. Return a dict `{group_tuple: {"rows": n, "total": t}}`
with groups sorted by key. Do it with plain loops (no `itertools.groupby`, no pandas). Then group ENCOUNTERS by
`(type, status)`.

Acceptance checks:

```python
from amerimed import ENCOUNTERS, CLAIMS
g = group_totals(ENCOUNTERS, ["type", "status"], "charge")
assert list(g)[0] == ("Emergency", "Closed")
assert g[("Outpatient", "Open")] == {"rows": 2, "total": 210.0}
assert g[("Inpatient", "Closed")] == {"rows": 1, "total": 5400.0}
assert sum(v["rows"] for v in g.values()) == 10
assert group_totals(CLAIMS, ["status"], "paid")[("Denied",)] == {"rows": 2, "total": 0.0}
```

### LOOP-E04 · Looping with an index

Find "readmission" pairs: a patient whose next encounter starts within `days` days of the previous one.
Write `readmissions(encounters, days)` that sorts by patient then date, loops once with `enumerate` (comparing item `i`
to item `i - 1`), and returns `(patient_id, first_encounter, second_encounter, gap_days)` tuples. Also return the
longest streak of consecutive encounters for one patient that are each within `days` of the previous.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
pairs, streak = readmissions(ENCOUNTERS, 30)
assert pairs == [(101, 1001, 1004, 28)]
pairs60, streak60 = readmissions(ENCOUNTERS, 70)
assert pairs60 == [(101, 1001, 1004, 28), (102, 1002, 1009, 69), (103, 1003, 1010, 70)]
assert streak == (101, 2)
extra = ENCOUNTERS + [{"encounter_id": 1011, "patient_id": 101, "date": "2024-02-20"}]
assert readmissions(extra, 30)[1] == (101, 3)
```

### LOOP-E05 · for loops, continue and pass

Write `reconcile(encounters, claims)` that loops over encounters once and builds a reconciliation report with a
`continue` for each case that is fully handled. Categories: `unbilled` (no claim; open encounters with no charge go
to `not_ready` instead), `short_paid` (paid claim where paid < 75% of billed), `denied`, `pending`, and `ok`.
Return `{category: [encounter_id, ...]}` with every encounter in exactly one category.

Acceptance checks:

```python
from amerimed import ENCOUNTERS, CLAIMS
r = reconcile(ENCOUNTERS, CLAIMS)
assert r == {"not_ready": [1010], "unbilled": [1008], "short_paid": [], "denied": [1003, 1009],
             "pending": [1005], "ok": [1001, 1002, 1004, 1006, 1007]}
assert sorted(sum(r.values(), [])) == sorted(e["encounter_id"] for e in ENCOUNTERS)
r2 = reconcile(ENCOUNTERS, [{**CLAIMS[0], "paid": 100.0}])
assert r2["short_paid"] == [1001]
```
