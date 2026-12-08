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

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### LIST-E01 · Methods (sort stability, multi-key)

Write `rank_encounters(encounters)` that sorts ENCOUNTERS by: status (Open first), then charge **descending** with
missing charges last, then date ascending. Do it two ways: (a) one `sorted` call with a tuple key, and (b) several
stable `list.sort` passes from the least to the most important key. Both must give the same order.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
a, b = rank_one_pass(ENCOUNTERS), rank_multi_pass(ENCOUNTERS)
assert [e["encounter_id"] for e in a] == [1005, 1008, 1010, 1002, 1007, 1003, 1009, 1004, 1001, 1006]
assert a == b
assert ENCOUNTERS[0]["encounter_id"] == 1001  # the input list is not changed
```

### LIST-E02 · Nested lists

A ward is a grid of beds: `ward = [[101, None, 103], [None, None, 106], [107, 108, None]]` (`None` = empty).
Write `find_block(ward, size)` returning the `(row, col)` of the first horizontal run of `size` empty beds (row by
row, left to right) or `None`; `transpose(ward)` without `zip`; and `rotate(ward)` (90° clockwise) as new lists.
**Trap:** `[[None] * 3] * 3` creates three references to one row; write `empty_ward(r, c)` that does not.

Acceptance checks:

```python
ward = [[101, None, 103], [None, None, 106], [107, 108, None]]
assert find_block(ward, 2) == (1, 0) and find_block(ward, 3) is None and find_block(ward, 1) == (0, 1)
assert transpose(ward) == [[101, None, 107], [None, None, 108], [103, 106, None]]
assert rotate(ward) == [[107, None, 101], [108, None, None], [None, 106, 103]]
w = empty_ward(2, 3); w[0][0] = 999
assert w == [[999, None, None], [None, None, None]]
assert ward[0] == [101, None, 103]
```

### LIST-E03 · Slicing

Write `windows(values, size, step=1)` returning overlapping slices, then `moving_average(values, size)` (rounded to
1 decimal), and `find_spike(values, size, jump)` returning the indexes where a reading is more than `jump` above the
average of the `size` readings before it. Use slicing only (no index arithmetic inside loops beyond the slice bounds).
Apply them to all VITALS systolic readings in date order.

Acceptance checks:

```python
from amerimed import VITALS
s = [v["systolic"] for v in sorted(VITALS, key=lambda v: v["date"])]
assert windows([1, 2, 3, 4, 5], 3, 2) == [[1, 2, 3], [3, 4, 5]]
assert windows([1, 2], 3) == []
assert moving_average(s, 3) == [132.7, 135.0, 131.3, 128.7, 138.7, 132.3]
assert find_spike(s, 3, 25) == [6]
```

### LIST-E04 · Comprehensions

Write a single nested list comprehension that produces, for every PROVIDER, a row
`[provider_name, n_encounters, n_distinct_patients, total_charge, denied_claims]`, sorted by total charge descending.
Missing charges count as 0. Helper dicts built with comprehensions are allowed; loops with `append` are not.

Acceptance checks:

```python
rows = provider_summary()
assert rows[0] == ["Dr. Samuel Ortiz", 1, 1, 8900.0, 0]
assert rows[1] == ["Dr. Priya Nair", 3, 3, 7820.0, 0]
assert rows[2] == ["Dr. Laura Kim", 2, 2, 2230.5, 2]
assert rows[3] == ["Dr. Thomas Reed", 4, 4, 540.0, 0]
```

### LIST-E05 · Modification while iterating

Removing items from a list while looping over it skips elements. Show the bug with a loop that removes every
encounter with charge < 1000 (it misses one), then write three correct versions: a comprehension, iterating over a
copy (`rows[:]`), and an in-place index loop that walks backwards with `del`. The in-place version must keep the same
list object (`id` unchanged).

Acceptance checks:

```python
from amerimed import ENCOUNTERS
expected = [1002, 1003, 1005, 1007]
rows = [e for e in ENCOUNTERS if e["charge"] is not None]
assert [e["encounter_id"] for e in buggy(list(rows))] != expected
assert [e["encounter_id"] for e in keep_comprehension(rows)] == expected
assert [e["encounter_id"] for e in remove_copy(list(rows))] == expected
r = list(rows); before = id(r)
assert [e["encounter_id"] for e in remove_backwards(r)] == expected and id(r) == before
```
