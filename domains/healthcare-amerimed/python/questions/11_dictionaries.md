# 11 · Python Dictionaries

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/python-dictionaries](https://github.com/tinitiateprime/python/tree/main/python-core-language/python-dictionaries)

Subtopics: creation, accessing elements, nested dictionaries, modification, methods and comprehensions.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### DICT-B01 · Creation

Create a dict for a patient with keys `id`, `name`, `age`, `insurance` using literal syntax, then the same with `dict(...)`
keyword syntax. Print both and check they are equal.

### DICT-B02 · Accessing elements

From `PATIENTS[1]` print the name with `[]` and the `"blood_type"` with `.get()` (missing key) and with a default `"unknown"`.

### DICT-B03 · Accessing elements

Show that `p["blood_type"]` raises KeyError (catch it).

### DICT-B04 · Modification

Copy `PATIENTS[0]` with `.copy()`, change `insurance` to `"Aetna"`, add a key `"allergies": ["Latex"]` and delete `"phone"`
with `del`. Print the result.

### DICT-B05 · Methods

Print the `.keys()`, `.values()` and `.items()` of `PROVIDERS[0]`.

### DICT-B06 · Methods

Use `.pop("email")` on a copy of `PATIENTS[2]` to remove and return the email, and `.pop("fax", None)` for a missing key.

### DICT-B07 · Methods

Merge `{"id": 101, "name": "Maria"}` with `{"insurance": "Medicare", "name": "Maria Lopez"}` using `.update()` and using the
`|` operator. Which value of `"name"` wins?

### DICT-B08 · Accessing elements

Loop through `ICD10_CODES` and print each key and value; then print only the descriptions.

### DICT-B09 · Accessing elements

Check whether the keys `"I10"` and `"Z99"` exist in `ICD10_CODES` using `in`.

### DICT-B10 · Creation

Create a dict mapping patient id to name from `PATIENTS` using a `for` loop.

### DICT-B11 · Comprehensions

Create the same id -> name dict with a dict comprehension, and print `len()` of it.

### DICT-B12 · Nested dictionaries

Create `chart = {"patient": {"id": 101, "name": "Maria"}, "vitals": {"bp": "128/82", "hr": 72}}` and print the name and
the heart rate.

### DICT-B13 · Methods

Use `.setdefault()` to add a `"status": "Active"` key to a copy of `PATIENTS[0]` only if it doesn't exist; call it twice
with different defaults and print the value.

### DICT-B14 · Methods

Create a dict with default 0 for each ward with `dict.fromkeys(["ICU", "ER", "Ward"], 0)` and then increase `"ER"` by 3.

### DICT-B15 · Modification

Clear a copy of `PROVIDERS[0]` with `.clear()` and print it; use `.popitem()` on another copy and print the removed pair.

## Intermediate

### DICT-I01 · Comprehensions

Count encounters per type into a dict with `.get(key, 0) + 1`.

### DICT-I02 · Methods

Group encounter ids by patient into `{patient_id: [encounter_ids]}` using `.setdefault(pid, []).append(...)`.

### DICT-I03 · Accessing elements

Build a lookup dict `providers_by_id` and use it to print each encounter with its provider name (a "join").

### DICT-I04 · Comprehensions

Invert `ICD10_CODES` (description -> code) with a comprehension, then filter it to descriptions containing `"pain"` or
`"fever"` (case-insensitive).

### DICT-I05 · Comprehensions

Build `{claim_id: collection_rate}` for every claim with a comprehension, rounded to 2 decimals, and keep only claims with a
rate below 0.85.

### DICT-I06 · Nested dictionaries

Build a nested dict `{state: {insurance: count}}` from PATIENTS and print it.

### DICT-I07 · Methods

Sort a dict of `{patient_id: total_charges}` by value descending and print the top 3 (treat None as 0).

### DICT-I08 · Modification

Rename keys in every PATIENTS record (on copies): `patient_id` -> `id`, `dob` -> `date_of_birth`, using a mapping dict
and a comprehension. Print the first converted record.

### DICT-I09 · Accessing elements

Safely read a deep value with chained `.get()` calls: from `chart = {"patient": {"contact": {"phone": None}}}` get
the phone, the email (missing key) and the address city (missing dict), returning `"n/a"` when missing.

### DICT-I10 · Methods

Dict views are live: get `keys = census.keys()`, add a ward, and show the view updated. Use set operations on two dicts'
keys to find wards present in both.

### DICT-I11 · Comprehensions

Convert `PATIENTS` into a dict of dicts keyed by patient id, keeping only `name`, `state` and `insurance` for each.

### DICT-I12 · Nested dictionaries

For each patient build a summary dict `{"name":..., "visits": n, "total": x, "types": set}` from ENCOUNTERS. Include
patients with no visits.

### DICT-I13 · Modification

Remove all keys whose value is None from every PATIENTS record (on copies) using a comprehension. Print records that
lost a key.

### DICT-I14 · Creation

Build a dict from two lists with `dict(zip(keys, values))`: keys `["drug", "dose_mg", "days"]`, values `["Metformin", 500, 90]`.
Then build a dict from a list of `(key, value)` tuples.

### DICT-I15 · Methods

Find the payer with the highest total paid using `max(totals, key=totals.get)`.

## Advanced

### DICT-A01 · Nested dictionaries

Write `deep_get(data, "a.b.0.c", default)` that walks nested dicts and lists using a dotted path (integer parts index lists).
Test it on a FHIR-like patient resource with `name.0.given.0`, `telecom.1.value` and a missing path.

### DICT-A02 · Nested dictionaries

Write `deep_merge(base, override)` that merges nested dicts recursively (override wins for leaves, dicts are merged, lists are
replaced) without mutating the inputs. Merge a default hospital config with a site-specific override.

### DICT-A03 · Comprehensions

Flatten a nested dict into dotted keys (`{"vitals.bp.sys": 128, ...}`) and write the reverse `unflatten`. Round-trip a nested
chart dict.

### DICT-A04 · Methods

Implement an LRU cache for patient lookups using a plain dict (insertion order) with capacity 3: on access move the key to the
end (`pop` + re-insert); when full evict the first key (`next(iter(d))`). Show the evictions for a sequence of lookups.

### DICT-A05 · Comprehensions

Build a full "patient 360" view: `{patient_id: {"name", "encounters": [{"id", "date", "provider", "claim": {...}|None,
"codes": [...]}], "meds": [...]}}` joining all tables with dict lookups (no nested scans). Print patient 101 with `pprint`.

### DICT-A06 · Methods

Subclass `dict` to create `CaseInsensitiveDict` for HTTP-style headers where `d["Content-Type"]` and `d["content-type"]` hit
the same entry. Override `__setitem__`, `__getitem__`, `__contains__` and `get`.

### DICT-A07 · Modification

Use `__missing__` to create an auto-vivifying dict (`tree()`), so `t["2024"]["01"]["Emergency"] = 1` works without
setdefault. Fill it with encounter counts by year > month > type and print it as nested plain dicts.

### DICT-A08 · Comprehensions

Create a dict of "dispatch" functions keyed by command name (`"count"`, `"total"`, `"avg"`, `"max"`) that run over the charge
column, and evaluate a list of command strings. Unknown commands should return an error message.

### DICT-A09 · Nested dictionaries

Compute a diff between two nested configuration dicts and report every changed leaf as `path: old -> new`, plus added and
removed paths.

### DICT-A10 · Methods

Show dict ordering guarantees and equality: two dicts with the same items in different order are `==` but `list(d)` differs.
Then show how `OrderedDict` equality differs, and `move_to_end`.

### DICT-A11 · Comprehensions

Pivot ENCOUNTERS into `{month: {type: total_charge}}` with every type present in every month (fill 0), using comprehensions
over the distinct months and types.

### DICT-A12 · Accessing elements

Measure dictionary lookup vs list search: find 1,000 patient ids in a list of 20,000 dict records vs a dict index keyed by
id. Print how many times faster the dict is (rounded) — results vary.

### DICT-A13 · Methods

Use `dict.get` with a sentinel object to distinguish "key missing" from "key present with value None" for the email of
patients 103, 104 and a missing key.

### DICT-A14 · Comprehensions

Detect duplicate patients by a normalised key (lower-case name without spaces + dob) using a dict of lists, and print groups
with more than one id. Add a duplicate `{"patient_id": 199, "name": "maria  LOPEZ", "dob": "1984-03-12"}` to test.

### DICT-A15 · Nested dictionaries

Validate a nested JSON-like order against a schema dict `{"patient_id": int, "drug": str, "dose": {"mg": int, "freq": str}}`
recursively; return a list of error paths. Test a good and a bad order.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### DICT-E01 · Nested dictionaries

Write `deep_get(d, path, default=None)` and `deep_set(d, path, value)` for dotted paths such as
`"patient.address.zip"`, where a numeric part indexes a list (`"encounters.0.charge"`). `deep_set` creates missing
dicts on the way but raises `TypeError` if it would have to walk *through* a non-container. Then write `flatten(d)`
that turns a nested dict/list structure into `{"a.b.0.c": value}` and `unflatten` that reverses it for dict-only paths.

Acceptance checks:

```python
rec = {"patient": {"id": 101, "address": {"state": "TX"}}, "encounters": [{"charge": 180.0}, {"charge": None}]}
assert deep_get(rec, "patient.address.state") == "TX" and deep_get(rec, "encounters.1.charge", 0) is None
assert deep_get(rec, "patient.phone.home", "n/a") == "n/a" and deep_get(rec, "encounters.5.charge", -1) == -1
deep_set(rec, "patient.address.zip", "78701"); assert rec["patient"]["address"]["zip"] == "78701"
try:
    deep_set(rec, "patient.id.x", 1); raise AssertionError
except TypeError:
    pass
flat = flatten(rec)
assert flat["encounters.0.charge"] == 180.0 and flat["patient.address.zip"] == "78701"
assert unflatten(flatten({"a": {"b": 1, "c": {"d": 2}}})) == {"a": {"b": 1, "c": {"d": 2}}}
```

### DICT-E02 · Methods (merge with conflict rules)

Two clinics send updates for the same patient. Write `merge_records(base, *updates, rules)` where `rules` maps a field
to a strategy: `"latest"` (last non-None value wins, the default), `"keep"` (first non-None value wins), `"max"`,
`"union"` (lists merged without duplicates, order kept). Return the merged dict and a `conflicts` dict listing
`{field: [all distinct non-None values seen]}` for fields where updates disagreed.

Acceptance checks:

```python
base = {"patient_id": 104, "email": None, "phone": "415-555-0104", "allergies": ["Penicillin"], "weight_kg": 80}
u1 = {"email": "rchen@example.com", "phone": "415-555-9999", "allergies": ["Latex"], "weight_kg": 82}
u2 = {"email": None, "phone": "415-555-1111", "allergies": ["Penicillin", "Sulfa"], "weight_kg": 81}
merged, conflicts = merge_records(base, u1, u2, rules={"phone": "keep", "weight_kg": "max", "allergies": "union"})
assert merged == {"patient_id": 104, "email": "rchen@example.com", "phone": "415-555-0104",
                  "allergies": ["Penicillin", "Latex", "Sulfa"], "weight_kg": 82}
assert conflicts == {"phone": ["415-555-0104", "415-555-9999", "415-555-1111"], "weight_kg": [80, 82, 81]}
```

### DICT-E03 · Comprehensions (indexes and joins)

Build in-memory indexes with dict comprehensions and use them to "join" the data like SQL. Write `patient_360(pid)`
returning one dict with the patient's name, insurance, a list of encounters (each with provider name, diagnosis
descriptions and claim status or `"unbilled"`), active drugs, last vitals by date, and `balance` = total charge minus
total paid. Build each index once (O(n)), not a nested scan per lookup.

Acceptance checks:

```python
p = patient_360(101)
assert p["name"] == "Maria Lopez" and p["drugs"] == ["Lisinopril", "Metformin"]
assert p["encounters"][1] == {"encounter_id": 1004, "date": "2024-02-02", "provider": "Dr. Priya Nair",
                              "diagnoses": ["Hypertension", "Type 2 diabetes"], "claim": "Paid"}
assert p["last_vitals"]["date"] == "2024-02-02" and p["balance"] == 100.0
q = patient_360(103)
assert q["encounters"][-1]["claim"] == "unbilled" and q["balance"] == 1250.5
assert patient_360(108)["encounters"] == [] and patient_360(108)["last_vitals"] is None
```

### DICT-E04 · Modification (inverting and grouping)

Write `invert(d)` that inverts a one-to-many mapping `{key: [values]}` into `{value: [keys]}` (keys in original order),
and `invert_unique(d)` for a one-to-one mapping that raises `ValueError` listing every duplicated value if the
inversion would lose data. Use them to map ICD-10 codes -> encounters from DIAGNOSES, and to invert
`{patient_id: email}` (where two patients share an email in the test).

Acceptance checks:

```python
from amerimed import DIAGNOSES, PATIENTS
by_enc = {}
for e, c in DIAGNOSES:
    by_enc.setdefault(e, []).append(c)
inv = invert(by_enc)
assert inv["I10"] == [1002, 1004, 1007] and inv["E11.9"] == [1001, 1004]
emails = {p["patient_id"]: p["email"] for p in PATIENTS if p["email"]}
assert invert_unique(emails)["jcarter@example.com"] == 102
try:
    invert_unique({**emails, 999: "jcarter@example.com", 998: "emily.d@example.com"}); raise AssertionError
except ValueError as e:
    assert "jcarter@example.com" in str(e) and "emily.d@example.com" in str(e)
```

### DICT-E05 · Methods (LRU cache with a dict)

Since Python 3.7 dicts keep insertion order. Use that to write an `LRUCache(capacity)` class for patient lookups
**without** `OrderedDict` or `functools`: `get(key)` returns the value or `None` and marks it recently used;
`put(key, value)` inserts/updates and evicts the least recently used key when full. Track `hits`, `misses` and
`evictions`. (Hint: `pop` and re-insert moves a key to the end; `next(iter(d))` is the oldest key.)

Acceptance checks:

```python
c = LRUCache(2)
c.put(101, "Maria"); c.put(102, "James")
assert c.get(101) == "Maria"          # 101 is now most recent
c.put(103, "Aisha")                    # evicts 102
assert c.get(102) is None and c.get(103) == "Aisha"
c.put(101, "Maria L.")                 # update, no eviction
assert list(c.data) == [103, 101] and c.evictions == 1
assert (c.hits, c.misses) == (2, 1)
```
