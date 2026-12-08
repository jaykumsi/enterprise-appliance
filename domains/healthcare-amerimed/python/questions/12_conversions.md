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

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### CONV-E01 · List of dicts <-> dict of lists (columnar)

Analytics tools want columns; APIs send rows. Write `to_columns(rows)` (list of dicts -> dict of lists) that handles
rows with **different keys** (missing values become `None`, column order = first time a key is seen) and
`to_rows(columns)` that reverses it and raises `ValueError` if the columns have different lengths. A round trip of
ENCOUNTERS must give back identical rows.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
cols = to_columns(ENCOUNTERS)
assert list(cols) == ["encounter_id", "patient_id", "provider_id", "date", "type", "status", "charge"]
assert cols["charge"][-1] is None and len(cols["date"]) == 10
assert to_rows(cols) == ENCOUNTERS
assert to_columns([{"a": 1}, {"b": 2}]) == {"a": [1, None], "b": [None, 2]}
try:
    to_rows({"a": [1, 2], "b": [1]}); raise AssertionError
except ValueError:
    pass
```

### CONV-E02 · List of tuples to dict (handling duplicate keys)

`dict(list_of_pairs)` silently keeps the **last** value for a repeated key. DIAGNOSES has encounter 1004 twice.
Write `pairs_to_dict(pairs, on_duplicate)` where `on_duplicate` is `"error"` (raise `KeyError` naming the key),
`"first"`, `"last"` or `"list"` (every key maps to a list of values). Show what `dict(DIAGNOSES)` loses.

Acceptance checks:

```python
from amerimed import DIAGNOSES
assert dict(DIAGNOSES)[1004] == "E11.9"
assert pairs_to_dict(DIAGNOSES, "first")[1004] == "I10"
assert pairs_to_dict(DIAGNOSES, "last") == dict(DIAGNOSES)
assert pairs_to_dict(DIAGNOSES, "list")[1004] == ["I10", "E11.9"] and pairs_to_dict(DIAGNOSES, "list")[1001] == ["E11.9"]
try:
    pairs_to_dict(DIAGNOSES, "error"); raise AssertionError
except KeyError as e:
    assert "1004" in str(e)
```

### CONV-E03 · List of tuples to tuple of lists (zip and unzip)

`zip(*rows)` "unzips" a list of tuples into columns, but it silently truncates to the shortest row. Write
`unzip(rows, fill=None, strict=False)`: with `strict=True` raise `ValueError` on ragged rows (use `zip(..., strict=True)`),
otherwise pad short rows with `fill` (use `itertools.zip_longest`). Return a tuple of lists. Use it to split
VITALS into `(dates, systolic, diastolic)` and to compute the mean pulse pressure (systolic - diastolic) with `map`.

Acceptance checks:

```python
from amerimed import VITALS
rows = [(v["date"], v["systolic"], v["diastolic"]) for v in VITALS]
dates, sys_, dia = unzip(rows)
assert dates[0] == "2024-01-05" and len(sys_) == 8
assert round(sum(map(lambda s, d: s - d, sys_, dia)) / len(sys_), 2) == 49.12
assert unzip([(1, 2), (3,)]) == ([1, 3], [2, None])
assert unzip([]) == ()
try:
    unzip([(1, 2), (3,)], strict=True); raise AssertionError
except ValueError:
    pass
```

### CONV-E04 · Dict to list of tuples (pivot)

Write `pivot(rows, index, columns, value, agg=sum, fill=0)` that turns long rows into a wide table returned as
`(header, list_of_tuples)`: one tuple per index value (sorted), one column per distinct `columns` value (sorted),
cells aggregated with `agg` over the non-None values (empty cells get `fill`). Pivot ENCOUNTERS to
provider_id x type with total charge, and with `agg=len` for counts.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
header, table = pivot(ENCOUNTERS, "provider_id", "type", "charge")
assert header == ("provider_id", "Emergency", "Inpatient", "Outpatient")
assert table == [(1, 2100.0, 5400.0, 320.0), (2, 0, 0, 540.0), (3, 2230.5, 0, 0), (4, 0, 8900.0, 0)]
_, counts = pivot(ENCOUNTERS, "provider_id", "type", "encounter_id", agg=len)
assert counts[1] == (2, 0, 0, 4)
```

### CONV-E05 · Nested conversions (tree from flat rows)

A reporting tool needs a nested JSON-ready structure. Write `nest(rows, keys)` that converts flat rows into nested
dicts by the given key fields, with the remaining fields in a list at the leaves, and `unnest(tree, keys)` that converts
back to flat rows. Nest ENCOUNTERS by `["type", "status"]`; the round trip must return the same set of rows.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
tree = nest(ENCOUNTERS, ["type", "status"])
assert sorted(tree) == ["Emergency", "Inpatient", "Outpatient"]
assert [e["encounter_id"] for e in tree["Outpatient"]["Open"]] == [1008, 1010]
assert "type" not in tree["Outpatient"]["Open"][0]
back = unnest(tree, ["type", "status"])
key = lambda r: r["encounter_id"]
assert sorted(back, key=key) == sorted(ENCOUNTERS, key=key)
```
