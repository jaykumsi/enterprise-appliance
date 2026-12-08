# 10 · Python Sets

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/python-sets](https://github.com/tinitiateprime/python/tree/main/python-core-language/python-sets)

Subtopics: creation, modification, operations (union, intersection, difference, symmetric difference), comprehensions, membership testing and frozen (immutable) sets.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### SET-B01 · Creation

Create a set of payers `{"Aetna", "Cigna", "Medicare"}`, an empty set (careful: `{}` is a dict) and a set from the list
`["TX", "NY", "TX", "CA"]`. Print each.

### SET-B02 · Creation

Build the set of unique states from `PATIENTS` and print it sorted with its size.

### SET-B03 · Modification

Start with `allergies = {"Latex"}`. `add` `"Penicillin"`, `update` with `["Sulfa", "Latex"]`, then `discard` `"Nuts"`
(not present) and `remove` `"Latex"`. Print after each step.

### SET-B04 · Modification

Show the difference between `remove` and `discard` for a missing item: catch the KeyError from `remove`.

### SET-B05 · Operations

`morning = {101, 102, 103}`, `evening = {103, 104}`. Print the union (all patients seen) and the intersection (seen twice).

### SET-B06 · Operations

Using the same sets, print patients seen only in the morning (difference) and patients seen in exactly one shift
(symmetric difference).

### SET-B07 · Operations

Repeat the previous two questions using methods: `union`, `intersection`, `difference`, `symmetric_difference`.

### SET-B08 · Membership testing

Check whether 108 is in the set of patient ids that have encounters, and whether 101 is.

### SET-B09 · Comprehensions

Create the set of all drug names from `PRESCRIPTIONS` with a set comprehension.

### SET-B10 · Frozen sets

Create a `frozenset` of public payers `("Medicare", "Medicaid")`. Show that `.add` is not available (catch AttributeError).

### SET-B11 · Creation

Remove duplicates from the list of encounter types and print how many distinct types there are.

### SET-B12 · Modification

Use `pop()` to take an arbitrary item from `{"ICU", "ER"}` until the set is empty, then `clear()` a second set.

### SET-B13 · Operations

Check subset/superset: is `{"I10"}` a subset of the set of all diagnosis codes in `DIAGNOSES`? Is that set a superset of
`{"I10", "E11.9"}`?

### SET-B14 · Membership testing

Check `isdisjoint`: do Medicare patients and Aetna patients share any patient id?

### SET-B15 · Creation

Sets are unordered and do not allow duplicates or unhashable items. Show `len({1, 1, 2})` and try to create `{[1, 2]}`.

## Intermediate

### SET-I01 · Operations

Find patients with no encounters: the set of all patient ids minus the set of patient ids in `ENCOUNTERS`.

### SET-I02 · Operations

Find encounters that have no claim (encounter ids minus claim encounter ids) and claims whose encounter id doesn't exist.

### SET-I03 · Comprehensions

Build the set of patient ids that had a Denied claim using a set comprehension that joins CLAIMS to ENCOUNTERS.

### SET-I04 · Operations

Use set operations on drug lists: which drugs do patients 101 and 102 both take? Which does 101 take that 102 doesn't?

### SET-I05 · Modification

Use in-place operators: `on_call = {"Nair", "Reed"}`; `|=` add `{"Kim"}`, `&=` keep only `{"Reed", "Kim", "Ortiz"}`,
`-=` remove `{"Kim"}`. Print after each.

### SET-I06 · Membership testing

Validate a list of submitted ICD-10 codes against the known codes (`ICD10_CODES` keys): print the invalid ones using a set
difference. Codes: `["I10", "E11.9", "Z00.0", "R50.9", "ABC"]`.

### SET-I07 · Operations

Find providers who saw BOTH Emergency and Outpatient encounters, and providers who saw Emergency only.

### SET-I08 · Comprehensions

Get the set of `(state, insurance)` combinations in PATIENTS and the set of states that have more than one insurer.

### SET-I09 · Membership testing

Remove duplicates from a list of patient check-ins `[101, 103, 101, 105, 103, 102]` while keeping first-seen order, using a
`seen` set.

### SET-I10 · Frozen sets

Use a `frozenset` as a dict key: map each pair of drugs that interact `frozenset({"Warfarin", "Ibuprofen"})` to a warning.
Look up the pair in either order.

### SET-I11 · Operations

Compute the Jaccard similarity of two patients' diagnosis code sets (|A∩B| / |A∪B|) for patients 101 and 102 (join
DIAGNOSES to ENCOUNTERS).

### SET-I12 · Operations

Combine several sets at once: union of the patient sets for each provider using `set().union(*list_of_sets)`, and the
intersection of the patient sets of providers 1 and 2 and 3 using `set.intersection(*...)`.

### SET-I13 · Membership testing

Write `has_all_required(record, required)` that returns the missing required fields as a set (keys whose value is missing
or None). Required: `{"patient_id", "name", "phone", "email"}`. Run it on all PATIENTS.

### SET-I14 · Comprehensions

Find the months (YYYY-MM) in which each encounter type occurred: build `{type: set_of_months}` and print the types that
occurred in every month.

### SET-I15 · Creation

Sets compare by membership: show `{1, 2, 3} == {3, 2, 1}`, and use sets to check if two lists of drug orders contain the
same drugs regardless of order and duplicates.

## Advanced

### SET-A01 · Operations

Build an inverted index: for every word in a set of clinical notes, a set of note ids containing it. Then answer the query
"fever AND cough NOT night" with set operations.

### SET-A02 · Comprehensions

Find "care gaps": patients on Lisinopril or with an I10 diagnosis (hypertensive) who have NO vitals reading with
systolic < 140 (never controlled). Combine sets from PRESCRIPTIONS, DIAGNOSES/ENCOUNTERS and VITALS.

### SET-A03 · Frozen sets

Group patients by their exact set of drugs using `frozenset` keys, and find the most common drug "regimen". Then compute
all 2-drug combinations across patients and count them (use `itertools.combinations` on sorted drug sets).

### SET-A04 · Membership testing

Benchmark membership tests: look up 1,000 random ids in a list vs a set of 50,000 ids. Print the speed-up factor (rounded)
and explain big-O in a comment.

### SET-A05 · Operations

Write `diff_records(old, new)` that returns `(added_keys, removed_keys, changed_keys)` as sets for two versions of a
patient dict. Use it to audit changes to patient 104 (new email, removed region, changed phone).

### SET-A06 · Comprehensions

Two patients are "linked" when they saw the same provider, and links are transitive (A-B and B-C puts A, B, C in one
group). Using sets, merge the per-provider patient sets into connected groups and print each group.

### SET-A07 · Frozen sets

Implement a set-based "role permissions" check for the EHR: roles map to frozensets of permissions; a user can have several
roles. Write `can(user_roles, *perms)` and test a nurse+billing user against `"view_chart"`, `"edit_claim"`, `"prescribe"`.

### SET-A08 · Operations

Reconcile two lists of claim ids: one from our billing system and one from the payer remittance file. Report matched,
missing at payer, unexpected from payer, and duplicates in either list (sets can't hold duplicates — detect them first).

### SET-A09 · Comprehensions

Use set comprehensions with conditions across nested data: find all `(provider_name, drug)` pairs where a provider saw a
patient who is prescribed that drug.

### SET-A10 · Membership testing

Explain hashing requirements: create a `PatientKey` class with `__eq__` but no `__hash__` and try to put it in a set. Then
implement `__hash__` consistently (based on patient_id) and show that two equal keys collapse into one set element.

### SET-A11 · Operations

Compute a Venn summary of three payer groups (patients with Medicare claims, Aetna claims, Denied claims): print the
count in each of the 7 regions (only A, A∩B only, A∩B∩C, ...).

### SET-A12 · Modification

Explain why mutating a set while iterating raises an error; then remove all patient ids below 105 from a set safely using a
comprehension and using `-=` with a computed set.

### SET-A13 · Comprehensions

Find "doctor shopping" patterns: patients who saw 2+ different providers within 30 days. Use sets of provider ids per patient
built from a sliding comparison of encounter dates.

### SET-A14 · Frozen sets

Find all distinct "symptom clusters" (sets of symptoms) reported by patients and identify clusters that are subsets of
other clusters (redundant), using frozensets and `<`.

### SET-A15 · Operations

Implement your own minimal `OrderedSet` class (keeps insertion order) on top of a dict, supporting `add`, `discard`,
`__contains__`, `__iter__`, `__len__` and `|`. Use it to collect states in first-seen order.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### SET-E01 · Set operations

Build a care-gap report with set algebra only (no loops inside the comparisons). From PATIENTS, ENCOUNTERS, CLAIMS,
PRESCRIPTIONS and DIAGNOSES compute these patient-id sets: `never_seen` (no encounter), `seen_not_billed`
(has an encounter with no claim), `diabetic_no_metformin` (diagnosed E11.9 but no Metformin), `on_meds_no_visit_q1`
(has a prescription but no encounter in 2024-01..03) and `any_gap` (union of all four).

Acceptance checks:

```python
g = care_gaps()
assert g["never_seen"] == {108}
assert g["seen_not_billed"] == {103, 107}
assert g["diabetic_no_metformin"] == set()
assert g["on_meds_no_visit_q1"] == set()
assert g["any_gap"] == {103, 107, 108}
```

### SET-E02 · Frozen sets

Drug interaction rules are unordered pairs, so `("Warfarin", "Ibuprofen")` and `("Ibuprofen", "Warfarin")` are the
same rule. Store rules in a dict keyed by `frozenset` pairs:
`{Warfarin+Ibuprofen: "bleeding risk", Lisinopril+Ibuprofen: "kidney risk", Metformin+Lisinopril: "monitor glucose"}`.
Write `interactions(drugs)` returning sorted `(drug_a, drug_b, warning)` for every interacting pair in a patient's drug
list (case-insensitive drug names), and run it for every patient in PRESCRIPTIONS plus a new Ibuprofen order for 101.

Acceptance checks:

```python
from amerimed import PRESCRIPTIONS
assert interactions(["warfarin", "IBUPROFEN"]) == [("Ibuprofen", "Warfarin", "bleeding risk")]
assert interactions(["Metformin", "Lisinopril", "Ibuprofen"]) == [
    ("Ibuprofen", "Lisinopril", "kidney risk"), ("Lisinopril", "Metformin", "monitor glucose")]
assert interactions(["Metformin"]) == [] and interactions([]) == []
assert by_patient(PRESCRIPTIONS) == {101: [("Lisinopril", "Metformin", "monitor glucose")]}
```

### SET-E03 · Set comprehensions and membership testing

Membership tests on a list are O(n); on a set they are O(1) on average. Write `dedupe_fast(rows, key)` that removes
duplicate rows (keeping the first) using a `seen` set, and `dedupe_slow` using a list. Generate 20,000 synthetic
encounter rows with 5,000 distinct patient ids, time both with `time.perf_counter`, and assert they give the same result
and the set version is faster. Also build, with one set comprehension, the set of `(patient_id, month)` pairs.

Acceptance checks:

```python
rows = [{"patient_id": i % 5000, "n": i} for i in range(20000)]
assert dedupe_fast(rows, "patient_id") == dedupe_slow(rows, "patient_id")
assert len(dedupe_fast(rows, "patient_id")) == 5000 and dedupe_fast(rows, "patient_id")[0]["n"] == 0
from amerimed import ENCOUNTERS
assert len(patient_months(ENCOUNTERS)) == 10 and (101, "2024-02") in patient_months(ENCOUNTERS)
```

### SET-E04 · Modification (add, discard, update in place)

Maintain isolation-room occupancy as sets. `apply(events)` processes `("admit", room, pid)`, `("discharge", room, pid)`
and `("transfer", from_room, to_room, pid)` events against `rooms = {room: set_of_pids}` with capacity 2 per room.
Rules: admitting into a full room or admitting a patient who is already in any room raises `ValueError`; discharging a
patient who is not there is ignored (`discard`); a transfer is all-or-nothing (if the target is full, nothing
changes). Return the final rooms with empty rooms removed.

Acceptance checks:

```python
ok = apply([("admit", "A", 101), ("admit", "A", 102), ("admit", "B", 103), ("transfer", "A", "B", 102),
            ("discharge", "A", 999), ("discharge", "A", 101)])
assert ok == {"B": {102, 103}}
for bad in ([("admit", "A", 1), ("admit", "A", 2), ("admit", "A", 3)], [("admit", "A", 1), ("admit", "B", 1)]):
    try:
        apply(bad); raise AssertionError
    except ValueError:
        pass
assert apply([("admit", "A", 1), ("admit", "B", 2), ("admit", "B", 3), ("transfer", "A", "B", 1)]) == {"A": {1}, "B": {2, 3}}
```

### SET-E05 · Symmetric difference (data reconciliation)

Two systems export patient ids: the EHR has PATIENTS, billing has `{101, 102, 103, 104, 105, 109, 110}`.
Write `compare(a, b)` returning a dict with `only_a`, `only_b`, `both` and `mismatch` (symmetric difference) plus a
`jaccard` similarity rounded to 3 places. Then write `compare_records(a_rows, b_rows, key, fields)` that also reports,
for ids in both, which fields differ (set of field names per id).

Acceptance checks:

```python
from amerimed import PATIENTS
r = compare({p["patient_id"] for p in PATIENTS}, {101, 102, 103, 104, 105, 109, 110})
assert r["only_a"] == {106, 107, 108} and r["only_b"] == {109, 110} and r["mismatch"] == {106, 107, 108, 109, 110}
assert r["jaccard"] == 0.5
billing = [{"patient_id": 101, "state": "TX", "insurance": "Medicare"}, {"patient_id": 102, "state": "NJ", "insurance": "Cigna"}]
assert compare_records(PATIENTS, billing, "patient_id", ["state", "insurance"]) == {102: {"state", "insurance"}}
```
