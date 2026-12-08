# 12 · Conversions Between Lists, Tuples and Dictionaries — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/12_conversions.md) · Source: [12_conversions.py](12_conversions.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### CONV-B01 · List to tuple

Convert `wards = ["ICU", "ER", "Ward"]` to a tuple and print both types.

```python
wards = ["ICU", "ER", "Ward"]
t = tuple(wards)
print(t, type(wards).__name__, type(t).__name__)
```

Output:

```text
('ICU', 'ER', 'Ward') list tuple
```

### CONV-B02 · Tuple to list

Convert `bp = (128, 82)` to a list, append the heart rate 72, and convert it back to a tuple.

```python
bp = (128, 82)
lst = list(bp)
lst.append(72)
print(lst, tuple(lst))
```

Output:

```text
[128, 82, 72] (128, 82, 72)
```

### CONV-B03 · List of tuples to dict

Convert `[("ICU", 5), ("ER", 8), ("Ward", 12)]` into a dict with `dict()`.

```python
print(dict([("ICU", 5), ("ER", 8), ("Ward", 12)]))
```

Output:

```text
{'ICU': 5, 'ER': 8, 'Ward': 12}
```

### CONV-B04 · Dict to list of tuples

Convert `{"ICU": 5, "ER": 8}` into a list of `(key, value)` tuples with `.items()`.

```python
print(list({"ICU": 5, "ER": 8}.items()))
```

Output:

```text
[('ICU', 5), ('ER', 8)]
```

### CONV-B05 · Dict to list of keys or values

From `ICD10_CODES` make a list of the codes and a list of the descriptions.

```python
from amerimed import ICD10_CODES
print(list(ICD10_CODES), list(ICD10_CODES.values()))
```

Output:

```text
['E11.9', 'I10', 'J45.909', 'M54.5', 'R50.9', 'S52.501A'] ['Type 2 diabetes', 'Hypertension', 'Asthma', 'Low back pain', 'Fever', 'Wrist fracture']
```

### CONV-B06 · List to dict

Convert the list of drugs `["Metformin", "Lisinopril", "Warfarin"]` into a dict with each drug as a key and `0` as the
value using `dict.fromkeys`.

```python
print(dict.fromkeys(["Metformin", "Lisinopril", "Warfarin"], 0))
```

Output:

```text
{'Metformin': 0, 'Lisinopril': 0, 'Warfarin': 0}
```

### CONV-B07 · List to dict

Convert `["Metformin", "Lisinopril", "Warfarin"]` into a dict `{index: drug}` using `enumerate`.

```python
print(dict(enumerate(["Metformin", "Lisinopril", "Warfarin"])))
```

Output:

```text
{0: 'Metformin', 1: 'Lisinopril', 2: 'Warfarin'}
```

### CONV-B08 · Tuple of tuples to dict

Convert `(("101", "Maria"), ("102", "James"))` into a dict.

```python
print(dict((("101", "Maria"), ("102", "James"))))
```

Output:

```text
{'101': 'Maria', '102': 'James'}
```

### CONV-B09 · Two lists to dict

Combine `ids = [101, 102, 103]` and `names = ["Maria", "James", "Aisha"]` into a dict with `zip`.

```python
ids, names = [101, 102, 103], ["Maria", "James", "Aisha"]
print(dict(zip(ids, names)))
```

Output:

```text
{101: 'Maria', 102: 'James', 103: 'Aisha'}
```

### CONV-B10 · String to list

Convert `"Metformin,Lisinopril"` into a list with `split`, and the list back into a string with `join`.

```python
lst = "Metformin,Lisinopril".split(",")
print(lst, ",".join(lst))
```

Output:

```text
['Metformin', 'Lisinopril'] Metformin,Lisinopril
```

### CONV-B11 · List to set and back

Convert the list of states from PATIENTS to a set (unique) and back to a sorted list.

```python
from amerimed import PATIENTS
print(sorted(set(p["state"] for p in PATIENTS)))
```

Output:

```text
['CA', 'FL', 'IL', 'NY', 'TX']
```

### CONV-B12 · Dict to tuple of lists

Convert `{"ICU": 5, "ER": 8}` into a tuple of two lists: `(keys, values)`.

```python
d = {"ICU": 5, "ER": 8}
print((list(d.keys()), list(d.values())))
```

Output:

```text
(['ICU', 'ER'], [5, 8])
```

### CONV-B13 · Tuple of lists to dict

Convert `(["ICU", "ER"], [5, 8])` (keys list, values list) into a dict.

```python
keys, values = (["ICU", "ER"], [5, 8])
print(dict(zip(keys, values)))
```

Output:

```text
{'ICU': 5, 'ER': 8}
```

### CONV-B14 · Range to list

Convert `range(101, 109)` into a list and a tuple of patient ids.

```python
print(list(range(101, 109)), tuple(range(101, 109)))
```

Output:

```text
[101, 102, 103, 104, 105, 106, 107, 108] (101, 102, 103, 104, 105, 106, 107, 108)
```

### CONV-B15 · String to tuple

Convert the date string `"2024-01-05"` into a tuple of ints `(2024, 1, 5)`.

```python
print(tuple(int(x) for x in "2024-01-05".split("-")))
```

Output:

```text
(2024, 1, 5)
```

## Intermediate

### CONV-I01 · List of tuples to tuple of lists

Convert `DIAGNOSES` (list of `(encounter_id, code)`) into a tuple of two lists `(encounter_ids, codes)` using `zip(*...)`.

```python
from amerimed import DIAGNOSES
eids, codes = map(list, zip(*DIAGNOSES))
print((eids, codes))
```

Output:

```text
([1001, 1002, 1003, 1004, 1004, 1005, 1006, 1007, 1008, 1009], ['E11.9', 'I10', 'R50.9', 'I10', 'E11.9', 'S52.501A', 'J45.909', 'I10', 'M54.5', 'R50.9'])
```

### CONV-I02 · Tuple of lists to list of tuples

Convert `(["Metformin", "Warfarin"], [500, 5], [90, 60])` (drugs, doses, days) into a list of `(drug, dose, days)` tuples.

```python
cols = (["Metformin", "Warfarin"], [500, 5], [90, 60])
print(list(zip(*cols)))
```

Output:

```text
[('Metformin', 500, 90), ('Warfarin', 5, 60)]
```

### CONV-I03 · List of dicts to dict

Convert PATIENTS (list of dicts) into a dict keyed by patient id, with the whole record as the value.

```python
from amerimed import PATIENTS
by_id = {p["patient_id"]: p for p in PATIENTS}
print(list(by_id), by_id[104]["name"])
```

Output:

```text
[101, 102, 103, 104, 105, 106, 107, 108] Robert Chen
```

### CONV-I04 · List of dicts to list of tuples

Convert CLAIMS into a list of tuples `(claim_id, payer, billed, paid)` — like rows for a database insert.

```python
from amerimed import CLAIMS
rows = [(c["claim_id"], c["payer"], c["billed"], c["paid"]) for c in CLAIMS]
print(rows[:3])
```

Output:

```text
[('C-5001', 'Medicare', 180.0, 144.0), ('C-5002', 'Aetna', 5400.0, 4860.0), ('C-5003', 'Cigna', 1250.5, 0.0)]
```

### CONV-I05 · List of tuples to list of dicts

Convert database-style rows `[(101, "Maria Lopez", "TX"), (102, "James Carter", "NY")]` plus a column list
`["id", "name", "state"]` into a list of dicts.

```python
columns = ["id", "name", "state"]
rows = [(101, "Maria Lopez", "TX"), (102, "James Carter", "NY")]
print([dict(zip(columns, r)) for r in rows])
```

Output:

```text
[{'id': 101, 'name': 'Maria Lopez', 'state': 'TX'}, {'id': 102, 'name': 'James Carter', 'state': 'NY'}]
```

### CONV-I06 · Dict of lists to list of dicts

Convert a column-oriented dict `{"drug": [...], "dose_mg": [...]}` built from PRESCRIPTIONS into row-oriented dicts, and back.

```python
from amerimed import PRESCRIPTIONS
cols = {"drug": [r["drug"] for r in PRESCRIPTIONS], "dose_mg": [r["dose_mg"] for r in PRESCRIPTIONS]}
rows = [dict(zip(cols, values)) for values in zip(*cols.values())]
back = {k: [r[k] for r in rows] for k in cols}
print(rows[:2], back == cols)
```

Output:

```text
[{'drug': 'Metformin', 'dose_mg': 500}, {'drug': 'Atorvastatin', 'dose_mg': 20}] True
```

### CONV-I07 · Dict to list of tuples

Convert `{patient_id: total_charge}` into a list of tuples sorted by total descending.

```python
from amerimed import ENCOUNTERS
totals = {}
for e in ENCOUNTERS:
    totals[e["patient_id"]] = totals.get(e["patient_id"], 0) + (e["charge"] or 0)
print(sorted(totals.items(), key=lambda kv: kv[1], reverse=True))
```

Output:

```text
[(104, 8900.0), (102, 6380.0), (106, 2100.0), (103, 1250.5), (101, 500.0), (107, 210.0), (105, 150.0)]
```

### CONV-I08 · List of tuples to dict

Convert `DIAGNOSES` into a dict `{encounter_id: [codes]}`. Note that `dict(DIAGNOSES)` would lose codes — show that too.

```python
from amerimed import DIAGNOSES
grouped = {}
for eid, code in DIAGNOSES:
    grouped.setdefault(eid, []).append(code)
print(grouped[1004], dict(DIAGNOSES)[1004])
```

Output:

```text
['I10', 'E11.9'] E11.9
```

### CONV-I09 · Dict inversion

Invert `{patient_id: insurance}` into `{insurance: [patient_ids]}`.

```python
from amerimed import PATIENTS
ins = {p["patient_id"]: p["insurance"] for p in PATIENTS}
inv = {}
for pid, plan in ins.items():
    inv.setdefault(plan, []).append(pid)
print(inv)
```

Output:

```text
{'Medicare': [101, 106], 'Aetna': [102, 105], 'Cigna': [103, 107], 'Medicaid': [104], 'Self-Pay': [108]}
```

### CONV-I10 · Nested list to dict

Convert the nested list `[["ICU", ["101A", "101B"]], ["ER", ["E1", "E2", "E3"]]]` into a dict of tuples
`{"ICU": ("101A", "101B"), ...}`.

```python
nested = [["ICU", ["101A", "101B"]], ["ER", ["E1", "E2", "E3"]]]
print({ward: tuple(beds) for ward, beds in nested})
```

Output:

```text
{'ICU': ('101A', '101B'), 'ER': ('E1', 'E2', 'E3')}
```

### CONV-I11 · Dict to list of keys or values

Get a list of the unique values in `{patient_id: state}` sorted, and the list of keys whose value is `"TX"`.

```python
from amerimed import PATIENTS
states = {p["patient_id"]: p["state"] for p in PATIENTS}
print(sorted(set(states.values())), [k for k, v in states.items() if v == "TX"])
```

Output:

```text
['CA', 'FL', 'IL', 'NY', 'TX'] [101, 105]
```

### CONV-I12 · Tuple to dict

Convert a flat tuple of alternating keys and values `("ICU", 5, "ER", 8, "Ward", 12)` into a dict using slicing.

```python
flat = ("ICU", 5, "ER", 8, "Ward", 12)
print(dict(zip(flat[::2], flat[1::2])))
```

Output:

```text
{'ICU': 5, 'ER': 8, 'Ward': 12}
```

### CONV-I13 · Dict to string

Convert a patient dict into a query string `key=value&key=value` (skip None values) and parse it back into a dict of strings.

```python
from amerimed import PATIENTS
p = PATIENTS[3]
qs = "&".join(f"{k}={v}" for k, v in p.items() if v is not None)
back = dict(pair.split("=", 1) for pair in qs.split("&"))
print(qs)
print(back["patient_id"], back["name"])
```

Output:

```text
patient_id=104&name=Robert Chen&dob=1975-01-30&gender=M&state=CA&region=West&insurance=Medicaid&phone=415-555-0104
104 Robert Chen
```

### CONV-I14 · List to dict

Count drug occurrences: convert the list of drug names into a `{drug: count}` dict (no Counter).

```python
from amerimed import PRESCRIPTIONS
counts = {}
for d in (r["drug"] for r in PRESCRIPTIONS):
    counts[d] = counts.get(d, 0) + 1
print(counts)
```

Output:

```text
{'Metformin': 1, 'Atorvastatin': 1, 'Lisinopril': 2, 'Ibuprofen': 1, 'Warfarin': 1, 'Amoxicillin': 1}
```

### CONV-I15 · Mixed conversions

Convert `VITALS` into a dict `{patient_id: [(date, "sys/dia"), ...]}` and then into a list of `(patient_id, latest_bp)` tuples.

```python
from amerimed import VITALS
hist = {}
for v in VITALS:
    hist.setdefault(v["patient_id"], []).append((v["date"], f"{v['systolic']}/{v['diastolic']}"))
latest = [(pid, max(readings)[1]) for pid, readings in hist.items()]
print(hist[101], latest)
```

Output:

```text
[('2024-01-05', '128/82'), ('2024-02-02', '135/85')] [(101, '135/85'), (102, '152/95'), (103, '118/76'), (104, '141/90'), (105, '110/70'), (106, '165/100'), (107, '122/80')]
```

## Advanced

### CONV-A01 · Table conversions

Write `to_columns(rows)` (list of dicts -> dict of lists, filling missing keys with None) and `to_rows(columns)` (the reverse).
Test on PATIENTS plus a row that has an extra key and is missing others; round-trip should preserve all values.

```python
from amerimed import PATIENTS
rows = PATIENTS[:2] + [{"patient_id": 300, "name": "New Patient", "mrn": "X9"}]

def to_columns(rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    return {k: [r.get(k) for r in rows] for k in keys}

def to_rows(cols):
    n = len(next(iter(cols.values())))
    return [{k: cols[k][i] for k in cols} for i in range(n)]

cols = to_columns(rows)
back = to_rows(cols)
print(list(cols), cols["mrn"])
print(all({k: v for k, v in b.items() if k in r} == r for b, r in zip(back, rows)))
```

Output:

```text
['patient_id', 'name', 'dob', 'gender', 'state', 'region', 'insurance', 'phone', 'email', 'mrn'] [None, None, 'X9']
True
```

### CONV-A02 · Nested conversions

Convert the flat ENCOUNTERS + CLAIMS tables into a nested structure `{payer: {status: [(encounter_id, paid)]}}` and then
flatten it back into a list of `(payer, status, encounter_id, paid)` tuples sorted.

```python
from amerimed import CLAIMS
nested = {}
for c in CLAIMS:
    nested.setdefault(c["payer"], {}).setdefault(c["status"], []).append((c["encounter_id"], c["paid"]))
flat = sorted((payer, status, eid, paid) for payer, by_status in nested.items()
              for status, items in by_status.items() for eid, paid in items)
print(nested)
print(flat[:3], len(flat) == len(CLAIMS))
```

Output:

```text
{'Medicare': {'Paid': [(1001, 144.0), (1004, 256.0), (1007, 1680.0)]}, 'Aetna': {'Paid': [(1002, 4860.0), (1006, 120.0)], 'Denied': [(1009, 0.0)]}, 'Cigna': {'Denied': [(1003, 0.0)]}, 'Medicaid': {'Pending': [(1005, 0.0)]}}
[('Aetna', 'Denied', 1009, 0.0), ('Aetna', 'Paid', 1002, 4860.0), ('Aetna', 'Paid', 1006, 120.0)] True
```

### CONV-A03 · Dict to list of tuples

Convert a dict into a list of tuples and back while handling non-unique values: write `invert_unique(d)` that raises
`ValueError` listing duplicate values, and `invert_multi(d)` that returns lists. Test on `{pid: state}`.

```python
from amerimed import PATIENTS
states = {p["patient_id"]: p["state"] for p in PATIENTS}

def invert_unique(d):
    out = {}
    dups = set()
    for k, v in d.items():
        if v in out:
            dups.add(v)
        out[v] = k
    if dups:
        raise ValueError(f"duplicate values: {sorted(dups)}")
    return out

def invert_multi(d):
    out = {}
    for k, v in d.items():
        out.setdefault(v, []).append(k)
    return out

try:
    invert_unique(states)
except ValueError as e:
    print(e)
print(invert_multi(states))
```

Output:

```text
duplicate values: ['CA', 'NY', 'TX']
{'TX': [101, 105], 'NY': [102, 108], 'IL': [103], 'CA': [104, 107], 'FL': [106]}
```

### CONV-A04 · Tuple conversions

Convert records into hashable tuples so you can use set operations to find rows that changed between two snapshots of
CLAIMS (the second has C-5005 Paid and a new C-5009). Convert dicts to `tuple(sorted(d.items()))` and back.

```python
import copy
from amerimed import CLAIMS
old = CLAIMS
new = copy.deepcopy(CLAIMS)
new[4].update(status="Paid", paid=8000.0)
new.append({"claim_id": "C-5009", "encounter_id": 1008, "payer": "Cigna", "billed": 210.0, "paid": 0.0, "status": "Pending"})
a = {tuple(sorted(d.items())) for d in old}
b = {tuple(sorted(d.items())) for d in new}
print("removed/changed (old):", [dict(t)["claim_id"] for t in a - b])
print("added/changed (new):", sorted(dict(t)["claim_id"] for t in b - a))
```

Output:

```text
removed/changed (old): ['C-5005']
added/changed (new): ['C-5005', 'C-5009']
```

### CONV-A05 · List to dict

Build a two-level index from ENCOUNTERS: `{(patient_id, month): [encounter_ids]}` and convert it into a nested dict
`{patient_id: {month: [ids]}}`, then into a sorted list of `(patient_id, month, count)` tuples.

```python
from amerimed import ENCOUNTERS
index = {}
for e in ENCOUNTERS:
    index.setdefault((e["patient_id"], e["date"][:7]), []).append(e["encounter_id"])
nested = {}
for (pid, month), ids in index.items():
    nested.setdefault(pid, {})[month] = ids
print(nested[101], nested[102])
print(sorted((pid, m, len(ids)) for (pid, m), ids in index.items())[:4])
```

Output:

```text
{'2024-01': [1001], '2024-02': [1004]} {'2024-01': [1002], '2024-03': [1009]}
[(101, '2024-01', 1), (101, '2024-02', 1), (102, '2024-01', 1), (102, '2024-03', 1)]
```

### CONV-A06 · Dict to tuple of lists

Convert a dict of vitals series `{"systolic": [...], "diastolic": [...], "temp": [...]}` built from VITALS into a tuple of
lists in a fixed column order, then into a CSV string (header + rows) without the csv module.

```python
from amerimed import VITALS
order = ("systolic", "diastolic", "temp_f")
series = {k: [v[k] for v in VITALS] for k in order}
cols = tuple(series[k] for k in order)
lines = [",".join(order)] + [",".join(map(str, row)) for row in zip(*cols)]
print("\n".join(lines[:4]))
```

Output:

```text
systolic,diastolic,temp_f
128,82,98.6
152,95,99.1
118,76,101.3
```

### CONV-A07 · Generic converter

Write `convert(data, target)` that converts between `list`, `tuple`, `set`, `dict` (from pairs or to pairs) with clear
errors when impossible (e.g. dict from a list of non-pairs). Demonstrate 6 conversions including an error.

```python
def convert(data, target):
    if target is dict:
        if isinstance(data, dict):
            return dict(data)
        try:
            return dict(data)
        except (TypeError, ValueError) as e:
            raise ValueError(f"cannot make dict from {data!r}: items must be pairs") from e
    if isinstance(data, dict):
        data = data.items()
    if target in (list, tuple, set):
        return target(data)
    raise TypeError(f"unsupported target {target}")

print(convert([("ICU", 5)], dict), convert({"ICU": 5}, list), convert(("a", "a", "b"), set),
      convert({"ER": 8}, tuple), convert([1, 2], tuple))
try:
    convert(["ICU", "ER", "Ward"], dict)
except ValueError as e:
    print(e)
```

Output:

```text
{'ICU': 5} [('ICU', 5)] {'a', 'b'} (('ER', 8),) (1, 2)
cannot make dict from ['ICU', 'ER', 'Ward']: items must be pairs
```

### CONV-A08 · JSON round trip

Convert a record containing a tuple, a set and int dict keys to JSON and back. Show what changes (tuple -> list, set fails,
int keys -> str) and write `encode`/`decode` helpers that preserve them.

```python
import json
record = {"bp": (128, 82), "allergies": {"Latex"}, "beds": {101: "A", 102: "B"}}
try:
    json.dumps(record)
except TypeError as e:
    print("TypeError:", e)
print(json.loads(json.dumps({"bp": (128, 82), "beds": {101: "A"}})))

def encode(o):
    if isinstance(o, tuple):
        return {"__tuple__": [encode(x) for x in o]}
    if isinstance(o, set):
        return {"__set__": sorted(encode(x) for x in o)}
    if isinstance(o, dict):
        return {"__dict__": [[encode(k), encode(v)] for k, v in o.items()]}
    return o

def decode(o):
    if isinstance(o, dict):
        if "__tuple__" in o:
            return tuple(decode(x) for x in o["__tuple__"])
        if "__set__" in o:
            return {decode(x) for x in o["__set__"]}
        if "__dict__" in o:
            return {decode(k): decode(v) for k, v in o["__dict__"]}
    return o

print(decode(json.loads(json.dumps(encode(record)))) == record)
```

Output:

```text
TypeError: Object of type set is not JSON serializable
{'bp': [128, 82], 'beds': {'101': 'A'}}
True
```

### CONV-A09 · List of tuples to dict

Convert a list of `(key, value)` pairs where the same key can appear many times into three different dicts: last value
wins, first value wins, and all values in a list. Use the DIAGNOSES list.

```python
from amerimed import DIAGNOSES
last = dict(DIAGNOSES)
first = {}
for k, v in DIAGNOSES:
    first.setdefault(k, v)
multi = {}
for k, v in DIAGNOSES:
    multi.setdefault(k, []).append(v)
print(last[1004], first[1004], multi[1004])
```

Output:

```text
E11.9 I10 ['I10', 'E11.9']
```

### CONV-A10 · Matrix conversions

Convert a dict of dicts (`{patient: {drug: dose}}`) into a 2-D list matrix with row/column labels (missing = 0), and back
to the dict of dicts without zero entries.

```python
from amerimed import PRESCRIPTIONS
dd = {}
for r in PRESCRIPTIONS:
    dd.setdefault(r["patient_id"], {})[r["drug"]] = r["dose_mg"]
rows = sorted(dd)
cols = sorted({d for m in dd.values() for d in m})
matrix = [[dd[r].get(c, 0) for c in cols] for r in rows]
back = {r: {c: v for c, v in zip(cols, row) if v} for r, row in zip(rows, matrix)}
print(cols)
print(matrix)
print(back == dd)
```

Output:

```text
['Amoxicillin', 'Atorvastatin', 'Ibuprofen', 'Lisinopril', 'Metformin', 'Warfarin']
[[0, 0, 0, 10, 500, 0], [0, 20, 0, 10, 0, 0], [0, 0, 400, 0, 0, 0], [0, 0, 0, 0, 0, 5], [500, 0, 0, 0, 0, 0]]
True
```

### CONV-A11 · Dict to list of tuples

Sort a dict by multiple criteria after converting to tuples: `{provider_name: (visits, total_charge)}` sorted by visits desc,
then charge desc, then name; convert the result back to a dict (order preserved).

```python
from amerimed import ENCOUNTERS, PROVIDERS
name = {p["provider_id"]: p["name"] for p in PROVIDERS}
stats = {}
for e in ENCOUNTERS:
    v, t = stats.get(name[e["provider_id"]], (0, 0.0))
    stats[name[e["provider_id"]]] = (v + 1, t + (e["charge"] or 0))
ordered = dict(sorted(stats.items(), key=lambda kv: (-kv[1][0], -kv[1][1], kv[0])))
print(ordered)
```

Output:

```text
{'Dr. Thomas Reed': (4, 540.0), 'Dr. Priya Nair': (3, 7820.0), 'Dr. Laura Kim': (2, 2230.5), 'Dr. Samuel Ortiz': (1, 8900.0)}
```

### CONV-A12 · Tuple of lists to dict

Given parallel lists that may differ in length (`ids`, `names`, `states`), convert them into a list of dicts using
`itertools.zip_longest` with a fill value, and with `zip(strict=True)` show the error when lengths differ.

```python
from itertools import zip_longest
ids, names, states = [101, 102, 103], ["Maria", "James"], ["TX", "NY", "IL"]
print([dict(zip(("id", "name", "state"), row)) for row in zip_longest(ids, names, states, fillvalue="?")])
try:
    list(zip(ids, names, states, strict=True))
except ValueError as e:
    print("ValueError:", e)
```

Output:

```text
[{'id': 101, 'name': 'Maria', 'state': 'TX'}, {'id': 102, 'name': 'James', 'state': 'NY'}, {'id': 103, 'name': '?', 'state': 'IL'}]
ValueError: zip() argument 2 is shorter than argument 1
```

### CONV-A13 · Dataclass conversions

Convert PATIENTS dicts into dataclass instances and back using `dataclasses.asdict` and `astuple`. Ignore unknown keys when
building the dataclass (use `dataclasses.fields`).

```python
from dataclasses import asdict, astuple, dataclass, fields
from amerimed import PATIENTS

@dataclass
class Patient:
    patient_id: int
    name: str
    state: str
    insurance: str

names = {f.name for f in fields(Patient)}
objs = [Patient(**{k: v for k, v in p.items() if k in names}) for p in PATIENTS]
print(objs[0], asdict(objs[1]), astuple(objs[2]))
```

Output:

```text
_.<locals>.Patient(patient_id=101, name='Maria Lopez', state='TX', insurance='Medicare') {'patient_id': 102, 'name': 'James Carter', 'state': 'NY', 'insurance': 'Aetna'} (103, 'Aisha Khan', 'IL', 'Cigna')
```

### CONV-A14 · Nested conversions

Convert a tree of departments (`{"Surgery": {"Ortho": {}, "General": {"Bariatric": {}}}, "Medicine": {"Cardio": {}}}`) into a
list of path tuples (`("Surgery", "General", "Bariatric")`) and back.

```python
tree = {"Surgery": {"Ortho": {}, "General": {"Bariatric": {}}}, "Medicine": {"Cardio": {}}}

def to_paths(t, prefix=()):
    paths = []
    for k, sub in t.items():
        paths.append(prefix + (k,))
        paths += to_paths(sub, prefix + (k,))
    return paths

def to_tree(paths):
    root = {}
    for path in paths:
        node = root
        for part in path:
            node = node.setdefault(part, {})
    return root

paths = to_paths(tree)
print(paths)
print(to_tree(paths) == tree)
```

Output:

```text
[('Surgery',), ('Surgery', 'Ortho'), ('Surgery', 'General'), ('Surgery', 'General', 'Bariatric'), ('Medicine',), ('Medicine', 'Cardio')]
True
```

### CONV-A15 · Performance

Compare three ways to convert 100,000 `(id, name)` tuples into a dict — `dict(pairs)`, a dict comprehension, and a for loop
with assignment — using timeit, and verify they produce equal dicts.

```python
import timeit
pairs = [(i, f"P{i}") for i in range(100_000)]

def loop():
    d = {}
    for k, v in pairs:
        d[k] = v
    return d

funcs = {"dict()": lambda: dict(pairs), "comprehension": lambda: {k: v for k, v in pairs}, "loop": loop}
print(len({frozenset(f().items()) for f in funcs.values()}) == 1)
t = {k: timeit.timeit(f, number=5) for k, f in funcs.items()}
print("fastest:", min(t, key=t.get))
```

Output:

```text
True
fastest: dict()
```

## Expert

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

```python
from amerimed import ENCOUNTERS

def to_columns(rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))  # ordered, unique
    return {k: [r.get(k) for r in rows] for k in keys}

def to_rows(columns):
    lengths = {len(v) for v in columns.values()}
    if len(lengths) > 1:
        raise ValueError(f"columns have different lengths: {sorted(lengths)}")
    return [dict(zip(columns, values)) for values in zip(*columns.values())]

cols = to_columns(ENCOUNTERS)
assert list(cols) == ["encounter_id", "patient_id", "provider_id", "date", "type", "status", "charge"]
assert cols["charge"][-1] is None and len(cols["date"]) == 10
assert to_rows(cols) == ENCOUNTERS
assert to_columns([{"a": 1}, {"b": 2}]) == {"a": [1, None], "b": [None, 2]}
try:
    to_rows({"a": [1, 2], "b": [1]})
    raise AssertionError
except ValueError as e:
    print(e)
print({k: v[:3] for k, v in cols.items()})
```

Output:

```text
columns have different lengths: [1, 2]
{'encounter_id': [1001, 1002, 1003], 'patient_id': [101, 102, 103], 'provider_id': [2, 1, 3], 'date': ['2024-01-05', '2024-01-09', '2024-01-15'], 'type': ['Outpatient', 'Inpatient', 'Emergency'], 'status': ['Closed', 'Closed', 'Closed'], 'charge': [180.0, 5400.0, 1250.5]}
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

```python
from amerimed import DIAGNOSES

def pairs_to_dict(pairs, on_duplicate):
    out = {}
    for k, v in pairs:
        if on_duplicate == "list":
            out.setdefault(k, []).append(v)
        elif k not in out or on_duplicate == "last":
            out[k] = v
        elif on_duplicate == "error":
            raise KeyError(f"duplicate key {k}")
    return out

print("dict() lost:", [p for p in DIAGNOSES if dict(DIAGNOSES)[p[0]] != p[1]])
assert dict(DIAGNOSES)[1004] == "E11.9"
assert pairs_to_dict(DIAGNOSES, "first")[1004] == "I10"
assert pairs_to_dict(DIAGNOSES, "last") == dict(DIAGNOSES)
assert pairs_to_dict(DIAGNOSES, "list")[1004] == ["I10", "E11.9"]
assert pairs_to_dict(DIAGNOSES, "list")[1001] == ["E11.9"]
try:
    pairs_to_dict(DIAGNOSES, "error")
    raise AssertionError
except KeyError as e:
    print("KeyError:", e)
    assert "1004" in str(e)
```

Output:

```text
dict() lost: [(1004, 'I10')]
KeyError: 'duplicate key 1004'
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

```python
from itertools import zip_longest
from amerimed import VITALS

def unzip(rows, fill=None, strict=False):
    if strict:
        return tuple(list(col) for col in zip(*rows, strict=True))
    return tuple(list(col) for col in zip_longest(*rows, fillvalue=fill))

rows = [(v["date"], v["systolic"], v["diastolic"]) for v in VITALS]
dates, sys_, dia = unzip(rows)
mean_pp = round(sum(map(lambda s, d: s - d, sys_, dia)) / len(sys_), 2)
print(dates[:3], mean_pp)
assert dates[0] == "2024-01-05" and len(sys_) == 8
assert mean_pp == 49.12
assert unzip([(1, 2), (3,)]) == ([1, 3], [2, None])
assert unzip([]) == ()
try:
    unzip([(1, 2), (3,)], strict=True)
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
```

Output:

```text
['2024-01-05', '2024-01-09', '2024-01-15'] 49.12
ValueError: zip() argument 2 is shorter than argument 1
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

```python
from amerimed import ENCOUNTERS

def pivot(rows, index, columns, value, agg=sum, fill=0):
    cols = sorted({r[columns] for r in rows})
    cells = {}
    for r in rows:
        cells.setdefault((r[index], r[columns]), [])
        if r[value] is not None:
            cells[(r[index], r[columns])].append(r[value])
    table = [(i, *(agg(cells[(i, c)]) if (i, c) in cells else fill for c in cols))
             for i in sorted({r[index] for r in rows})]
    return (index, *cols), table

header, table = pivot(ENCOUNTERS, "provider_id", "type", "charge")
print(header)
for row in table:
    print(row)
assert header == ("provider_id", "Emergency", "Inpatient", "Outpatient")
assert table == [(1, 2100.0, 5400.0, 320.0), (2, 0, 0, 540.0), (3, 2230.5, 0, 0), (4, 0, 8900.0, 0)]
_, counts = pivot(ENCOUNTERS, "provider_id", "type", "encounter_id", agg=len)
assert counts[1] == (2, 0, 0, 4)
```

Output:

```text
('provider_id', 'Emergency', 'Inpatient', 'Outpatient')
(1, 2100.0, 5400.0, 320.0)
(2, 0, 0, 540.0)
(3, 2230.5, 0, 0)
(4, 0, 8900.0, 0)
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

```python
from amerimed import ENCOUNTERS

def nest(rows, keys):
    tree = {}
    for r in rows:
        node = tree
        for k in keys[:-1]:
            node = node.setdefault(r[k], {})
        node.setdefault(r[keys[-1]], []).append({f: v for f, v in r.items() if f not in keys})
    return tree

def unnest(tree, keys, prefix=None):
    prefix = prefix or {}
    k, rest = keys[0], keys[1:]
    out = []
    for value, child in tree.items():
        if rest:
            out += unnest(child, rest, {**prefix, k: value})
        else:
            out += [{**prefix, k: value, **leaf} for leaf in child]
    return out

tree = nest(ENCOUNTERS, ["type", "status"])
assert sorted(tree) == ["Emergency", "Inpatient", "Outpatient"]
assert [e["encounter_id"] for e in tree["Outpatient"]["Open"]] == [1008, 1010]
assert "type" not in tree["Outpatient"]["Open"][0]
back = unnest(tree, ["type", "status"])

def key(r):
    return r["encounter_id"]

assert sorted(back, key=key) == sorted(ENCOUNTERS, key=key)
print({t: {s: [e["encounter_id"] for e in v] for s, v in d.items()} for t, d in tree.items()})
```

Output:

```text
{'Outpatient': {'Closed': [1001, 1004, 1006], 'Open': [1008, 1010]}, 'Inpatient': {'Closed': [1002], 'Open': [1005]}, 'Emergency': {'Closed': [1003, 1007, 1009]}}
```
