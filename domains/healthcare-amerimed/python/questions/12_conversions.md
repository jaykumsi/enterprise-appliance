# 12 · Conversions Between Lists, Tuples and Dictionaries

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/conversions-between-lists-tuples-and-dictionaries](https://github.com/tinitiateprime/python/tree/main/python-core-language/conversions-between-lists-tuples-and-dictionaries)

Subtopics: list to tuple, list to dict, list of tuples to dict, list of tuples to tuple of lists, tuple to list, tuple of tuples to dict, tuple of lists to dict, tuple of lists to list of tuples, dict to list of tuples, dict to list of keys/values, dict to tuple of lists.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### CONV-B01 · List to tuple

Convert `wards = ["ICU", "ER", "Ward"]` to a tuple and print both types.

### CONV-B02 · Tuple to list

Convert `bp = (128, 82)` to a list, append the heart rate 72, and convert it back to a tuple.

### CONV-B03 · List of tuples to dict

Convert `[("ICU", 5), ("ER", 8), ("Ward", 12)]` into a dict with `dict()`.

### CONV-B04 · Dict to list of tuples

Convert `{"ICU": 5, "ER": 8}` into a list of `(key, value)` tuples with `.items()`.

### CONV-B05 · Dict to list of keys or values

From `ICD10_CODES` make a list of the codes and a list of the descriptions.

### CONV-B06 · List to dict

Convert the list of drugs `["Metformin", "Lisinopril", "Warfarin"]` into a dict with each drug as a key and `0` as the
value using `dict.fromkeys`.

### CONV-B07 · List to dict

Convert `["Metformin", "Lisinopril", "Warfarin"]` into a dict `{index: drug}` using `enumerate`.

### CONV-B08 · Tuple of tuples to dict

Convert `(("101", "Maria"), ("102", "James"))` into a dict.

### CONV-B09 · Two lists to dict

Combine `ids = [101, 102, 103]` and `names = ["Maria", "James", "Aisha"]` into a dict with `zip`.

### CONV-B10 · String to list

Convert `"Metformin,Lisinopril"` into a list with `split`, and the list back into a string with `join`.

### CONV-B11 · List to set and back

Convert the list of states from PATIENTS to a set (unique) and back to a sorted list.

### CONV-B12 · Dict to tuple of lists

Convert `{"ICU": 5, "ER": 8}` into a tuple of two lists: `(keys, values)`.

### CONV-B13 · Tuple of lists to dict

Convert `(["ICU", "ER"], [5, 8])` (keys list, values list) into a dict.

### CONV-B14 · Range to list

Convert `range(101, 109)` into a list and a tuple of patient ids.

### CONV-B15 · String to tuple

Convert the date string `"2024-01-05"` into a tuple of ints `(2024, 1, 5)`.

## Intermediate

### CONV-I01 · List of tuples to tuple of lists

Convert `DIAGNOSES` (list of `(encounter_id, code)`) into a tuple of two lists `(encounter_ids, codes)` using `zip(*...)`.

### CONV-I02 · Tuple of lists to list of tuples

Convert `(["Metformin", "Warfarin"], [500, 5], [90, 60])` (drugs, doses, days) into a list of `(drug, dose, days)` tuples.

### CONV-I03 · List of dicts to dict

Convert PATIENTS (list of dicts) into a dict keyed by patient id, with the whole record as the value.

### CONV-I04 · List of dicts to list of tuples

Convert CLAIMS into a list of tuples `(claim_id, payer, billed, paid)` — like rows for a database insert.

### CONV-I05 · List of tuples to list of dicts

Convert database-style rows `[(101, "Maria Lopez", "TX"), (102, "James Carter", "NY")]` plus a column list
`["id", "name", "state"]` into a list of dicts.

### CONV-I06 · Dict of lists to list of dicts

Convert a column-oriented dict `{"drug": [...], "dose_mg": [...]}` built from PRESCRIPTIONS into row-oriented dicts, and back.

### CONV-I07 · Dict to list of tuples

Convert `{patient_id: total_charge}` into a list of tuples sorted by total descending.

### CONV-I08 · List of tuples to dict

Convert `DIAGNOSES` into a dict `{encounter_id: [codes]}`. Note that `dict(DIAGNOSES)` would lose codes — show that too.

### CONV-I09 · Dict inversion

Invert `{patient_id: insurance}` into `{insurance: [patient_ids]}`.

### CONV-I10 · Nested list to dict

Convert the nested list `[["ICU", ["101A", "101B"]], ["ER", ["E1", "E2", "E3"]]]` into a dict of tuples
`{"ICU": ("101A", "101B"), ...}`.

### CONV-I11 · Dict to list of keys or values

Get a list of the unique values in `{patient_id: state}` sorted, and the list of keys whose value is `"TX"`.

### CONV-I12 · Tuple to dict

Convert a flat tuple of alternating keys and values `("ICU", 5, "ER", 8, "Ward", 12)` into a dict using slicing.

### CONV-I13 · Dict to string

Convert a patient dict into a query string `key=value&key=value` (skip None values) and parse it back into a dict of strings.

### CONV-I14 · List to dict

Count drug occurrences: convert the list of drug names into a `{drug: count}` dict (no Counter).

### CONV-I15 · Mixed conversions

Convert `VITALS` into a dict `{patient_id: [(date, "sys/dia"), ...]}` and then into a list of `(patient_id, latest_bp)` tuples.

## Advanced

### CONV-A01 · Table conversions

Write `to_columns(rows)` (list of dicts -> dict of lists, filling missing keys with None) and `to_rows(columns)` (the reverse).
Test on PATIENTS plus a row that has an extra key and is missing others; round-trip should preserve all values.

### CONV-A02 · Nested conversions

Convert the flat ENCOUNTERS + CLAIMS tables into a nested structure `{payer: {status: [(encounter_id, paid)]}}` and then
flatten it back into a list of `(payer, status, encounter_id, paid)` tuples sorted.

### CONV-A03 · Dict to list of tuples

Convert a dict into a list of tuples and back while handling non-unique values: write `invert_unique(d)` that raises
`ValueError` listing duplicate values, and `invert_multi(d)` that returns lists. Test on `{pid: state}`.

### CONV-A04 · Tuple conversions

Convert records into hashable tuples so you can use set operations to find rows that changed between two snapshots of
CLAIMS (the second has C-5005 Paid and a new C-5009). Convert dicts to `tuple(sorted(d.items()))` and back.

### CONV-A05 · List to dict

Build a two-level index from ENCOUNTERS: `{(patient_id, month): [encounter_ids]}` and convert it into a nested dict
`{patient_id: {month: [ids]}}`, then into a sorted list of `(patient_id, month, count)` tuples.

### CONV-A06 · Dict to tuple of lists

Convert a dict of vitals series `{"systolic": [...], "diastolic": [...], "temp": [...]}` built from VITALS into a tuple of
lists in a fixed column order, then into a CSV string (header + rows) without the csv module.

### CONV-A07 · Generic converter

Write `convert(data, target)` that converts between `list`, `tuple`, `set`, `dict` (from pairs or to pairs) with clear
errors when impossible (e.g. dict from a list of non-pairs). Demonstrate 6 conversions including an error.

### CONV-A08 · JSON round trip

Convert a record containing a tuple, a set and int dict keys to JSON and back. Show what changes (tuple -> list, set fails,
int keys -> str) and write `encode`/`decode` helpers that preserve them.

### CONV-A09 · List of tuples to dict

Convert a list of `(key, value)` pairs where the same key can appear many times into three different dicts: last value
wins, first value wins, and all values in a list. Use the DIAGNOSES list.

### CONV-A10 · Matrix conversions

Convert a dict of dicts (`{patient: {drug: dose}}`) into a 2-D list matrix with row/column labels (missing = 0), and back
to the dict of dicts without zero entries.

### CONV-A11 · Dict to list of tuples

Sort a dict by multiple criteria after converting to tuples: `{provider_name: (visits, total_charge)}` sorted by visits desc,
then charge desc, then name; convert the result back to a dict (order preserved).

### CONV-A12 · Tuple of lists to dict

Given parallel lists that may differ in length (`ids`, `names`, `states`), convert them into a list of dicts using
`itertools.zip_longest` with a fill value, and with `zip(strict=True)` show the error when lengths differ.

### CONV-A13 · Dataclass conversions

Convert PATIENTS dicts into dataclass instances and back using `dataclasses.asdict` and `astuple`. Ignore unknown keys when
building the dataclass (use `dataclasses.fields`).

### CONV-A14 · Nested conversions

Convert a tree of departments (`{"Surgery": {"Ortho": {}, "General": {"Bariatric": {}}}, "Medicine": {"Cardio": {}}}`) into a
list of path tuples (`("Surgery", "General", "Bariatric")`) and back.

### CONV-A15 · Performance

Compare three ways to convert 100,000 `(id, name)` tuples into a dict — `dict(pairs)`, a dict comprehension, and a for loop
with assignment — using timeit, and verify they produce equal dicts.
