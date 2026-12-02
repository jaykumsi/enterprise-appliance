# 08 · Python Lists

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/python-lists](https://github.com/tinitiateprime/python/tree/main/python-core-language/python-lists)

Subtopics: creation, accessing elements, nested lists, slicing, operations, methods, modification and comprehensions.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### LIST-B01 · Creation

Create a list `wards = ["ICU", "ER", "Pediatrics"]`, an empty list `queue = []` and a list from `range(101, 106)`. Print all three.

### LIST-B02 · Accessing elements

From `drugs = ["Metformin", "Lisinopril", "Warfarin", "Ibuprofen"]` print the first, the last and the second-to-last drug.

### LIST-B03 · Slicing

`temps = [98.6, 99.1, 101.3, 98.4, 98.9, 99.8]`. Print the first three, the last two and every second reading.

### LIST-B04 · Methods

Start with `queue = ["101"]`. `append` `"102"`, `insert` `"100"` at position 0, `extend` with `["103", "104"]`. Print after each step.

### LIST-B05 · Methods

From `queue = ["100", "101", "102", "103"]` remove `"101"` with `remove`, pop the last item and pop the first item. Print
what was popped and the final list.

### LIST-B06 · Methods

Sort `charges = [180.0, 5400.0, 1250.5, 320.0]` ascending with `.sort()`, then descending with `sorted(..., reverse=True)`.

### LIST-B07 · Operations

Print `len`, `sum`, `min` and `max` of `[72, 88, 104, 70, 79]` (heart rates).

### LIST-B08 · Operations

Concatenate `morning = ["101", "102"]` and `evening = ["105"]` with `+`, and repeat `["--"]` 3 times with `*`.

### LIST-B09 · Modification

Change the second drug in `["Metformin", "Lisinopril", "Warfarin"]` to `"Enalapril"` by index.

### LIST-B10 · Methods

Count how many times `"Lisinopril"` appears in the drug list built from `PRESCRIPTIONS` and find the index of the first `"Warfarin"`.

### LIST-B11 · Nested lists

A bed map `beds = [["101A", "101B"], ["201A", "201B", "201C"]]`. Print the second floor's list, then bed `"201C"`.

### LIST-B12 · Comprehensions

Build a list of all patient names from `PATIENTS` with a list comprehension.

### LIST-B13 · Comprehensions

Build a list of temperatures in Celsius from `[98.6, 101.3, 99.1]` (`(f - 32) * 5 / 9`, rounded to 1 decimal).

### LIST-B14 · Methods

Reverse `["Triage", "Exam", "Lab", "Discharge"]` in place with `.reverse()` and print it; then clear the list with `.clear()`.

### LIST-B15 · Operations

Check with `in` whether `"Warfarin"` is in the drug list from `PRESCRIPTIONS`, and whether `"Aspirin"` is not.

## Intermediate

### LIST-I01 · Comprehensions

Using a comprehension with a condition, list encounter ids with charge above 1000 (skip None).

### LIST-I02 · Methods

Sort `PATIENTS` by date of birth (oldest first) with `sorted(key=...)` and print `name dob`. Then sort by state, then name.

### LIST-I03 · Copying

Show the difference between `b = a`, `b = a.copy()` and `copy.deepcopy(a)` for `a = [["Latex"], ["Penicillin"]]` by
modifying `b` and printing `a` each time.

### LIST-I04 · Nested lists

Build a 2-D list (matrix) of systolic/diastolic pairs from `VITALS`, then compute the column averages with nested loops or `zip(*m)`.

### LIST-I05 · Slicing

Use slice assignment: in `steps = ["Triage", "Exam", "Discharge"]` insert `["Lab", "Imaging"]` before `"Discharge"` with
`steps[2:2] = ...`, then replace the first two items with `["Check-in"]`, and delete the last item with `del steps[-1:]`.

### LIST-I06 · Comprehensions

Flatten a nested list of diagnoses per encounter `[["I10"], ["E11.9", "I10"], [], ["R50.9"]]` into one list with a nested
comprehension, then remove duplicates while keeping order.

### LIST-I07 · Modification

Remove all None charges from a list of charges built from `ENCOUNTERS` in place (without creating a new list object). Show
the id stays the same. Hint: slice assignment `charges[:] = ...`.

### LIST-I08 · Operations

Use `zip` to build a list of `(name, insurance)` tuples from two lists, and `enumerate` to print them numbered.

### LIST-I09 · Methods

Find the top 3 most expensive encounters (skip None) using `sorted` with a key and slicing, and print id and charge.

### LIST-I10 · Accessing elements

Safely get an element by index: write `get(lst, i, default=None)` that returns the default instead of raising IndexError.
Test with indices 0, 10 and -1 on the wards list.

### LIST-I11 · Comprehensions

Build a list of `"pid:drug"` strings for patients taking more than one drug, using comprehensions only.

### LIST-I12 · Operations

Split the list of encounters into chunks of 3 for batch processing and print each batch's ids.

### LIST-I13 · Methods

Use a list as a stack (`append`/`pop`) to undo chart edits: push three edits, undo two, print the remaining edits.

### LIST-I14 · Nested lists

Transpose a weekly staffing matrix (rows = wards ICU/ER/Ward, columns = Mon-Fri nurse counts) so rows become days. Print it.

### LIST-I15 · Comprehensions

Create a list of `(patient_id, age_group)` using a conditional expression in a comprehension (age on 2024-01-01 from dob
year only: <18 child, <65 adult, else senior).

## Advanced

### LIST-A01 · Methods

Keep a waiting list sorted by priority as items arrive using `bisect.insort` with a key (Python 3.10+). Insert
`(esi, arrival, patient)` tuples in random order and show the list stays sorted; then pop the most urgent.

### LIST-A02 · Modification

Explain why removing items while iterating a list skips elements: try to remove all Closed encounters from a list in a
`for` loop and show the wrong result. Then fix it three ways (iterate a copy, comprehension, iterate backwards by index).

### LIST-A03 · Comprehensions

Write `group_by(rows, key)` returning a list of `(key_value, [rows])` in first-seen order, using only lists (no dict).
Group ENCOUNTERS by type and print the counts. Then explain why a dict-based version is O(n) and the list version O(n·k).

### LIST-A04 · Nested lists

Represent a hospital floor as a grid (`"."` free, `"#"` wall, `"B"` bed). Find the shortest path length from the nurse
station `S` to every bed using BFS over the 2-D list. Print each bed coordinate and distance.

### LIST-A05 · Methods

Merge two already-sorted lists of appointment times (`["08:00","09:30","13:00"]` and `["09:00","09:30","16:00"]`) into one
sorted list without calling `sort` (two-pointer merge), keeping duplicates. Compare with `heapq.merge`.

### LIST-A06 · Comprehensions

Compute, with comprehensions only, a list of `(patient_name, total_billed, total_paid)` by joining PATIENTS ->
ENCOUNTERS -> CLAIMS. Patients with no claims should show 0. Sort by total_billed descending.

### LIST-A07 · Operations

Implement a fixed-size rolling window of the last 3 heart-rate readings with a list (drop the oldest when full) and print
the rolling average after each reading. Then do the same with `collections.deque(maxlen=3)`.

### LIST-A08 · Slicing

Use a `slice` object to name and reuse field positions when parsing fixed-width records:
`"101Maria Lopez     19840312TX"` -> id (0:3), name (3:18), dob (18:26), state (26:28). Parse three records.

### LIST-A09 · Methods

Sort patients with a custom comparison using `functools.cmp_to_key`: Medicare first, then Medicaid, then others; within the
same group by age (oldest first); names as final tie-breaker.

### LIST-A10 · Comprehensions

Measure the speed of a list comprehension vs a `for` loop with `append` vs `map` + lambda for converting 100,000 °F values
to °C. Print which is fastest (timeit, 20 runs) and verify the results are equal.

### LIST-A11 · Nested lists

Avoid the `[[0] * 3] * 3` aliasing bug when building a 3x3 bed-occupancy grid: show the bug, then build it correctly and mark
bed (1, 2) as occupied.

### LIST-A12 · Operations

Find patients that appear in ENCOUNTERS but not in PRESCRIPTIONS, and vice versa, using only lists (no sets), then redo it
with sets and compare the results.

### LIST-A13 · Methods

Implement `paginate(items, page, per_page)` returning `{"page", "pages", "items"}` with validation (page out of range -> empty
items). Page through all ENCOUNTERS 4 per page.

### LIST-A14 · Comprehensions

Use a nested comprehension to build a "patient × month" visit-count matrix (rows patients 101-108, columns 2024-01..03)
and print it with labels.

### LIST-A15 · Modification

Write `dedupe_patients(rows)` that removes duplicate patient rows where duplicates have the same name (case-insensitive,
stripped) and dob, keeping the row with the most non-None fields. Test with PATIENTS plus two near-duplicates.
