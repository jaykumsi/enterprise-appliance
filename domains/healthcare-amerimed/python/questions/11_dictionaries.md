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
