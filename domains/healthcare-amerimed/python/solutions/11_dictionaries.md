# 11 · Python Dictionaries — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/11_dictionaries.md) · Source: [11_dictionaries.py](11_dictionaries.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### DICT-B01 · Creation

Create a dict for a patient with keys `id`, `name`, `age`, `insurance` using literal syntax, then the same with `dict(...)`
keyword syntax. Print both and check they are equal.

```python
a = {"id": 101, "name": "Maria Lopez", "age": 40, "insurance": "Medicare"}
b = dict(id=101, name="Maria Lopez", age=40, insurance="Medicare")
print(a, a == b)
```

Output:

```text
{'id': 101, 'name': 'Maria Lopez', 'age': 40, 'insurance': 'Medicare'} True
```

### DICT-B02 · Accessing elements

From `PATIENTS[1]` print the name with `[]` and the `"blood_type"` with `.get()` (missing key) and with a default `"unknown"`.

```python
from amerimed import PATIENTS
p = PATIENTS[1]
print(p["name"], p.get("blood_type"), p.get("blood_type", "unknown"))
```

Output:

```text
James Carter None unknown
```

### DICT-B03 · Accessing elements

Show that `p["blood_type"]` raises KeyError (catch it).

```python
from amerimed import PATIENTS
try:
    PATIENTS[1]["blood_type"]
except KeyError as e:
    print("KeyError:", e)
```

Output:

```text
KeyError: 'blood_type'
```

### DICT-B04 · Modification

Copy `PATIENTS[0]` with `.copy()`, change `insurance` to `"Aetna"`, add a key `"allergies": ["Latex"]` and delete `"phone"`
with `del`. Print the result.

```python
from amerimed import PATIENTS
p = PATIENTS[0].copy()
p["insurance"] = "Aetna"
p["allergies"] = ["Latex"]
del p["phone"]
print(p)
```

Output:

```text
{'patient_id': 101, 'name': 'Maria Lopez', 'dob': '1984-03-12', 'gender': 'F', 'state': 'TX', 'region': 'South', 'insurance': 'Aetna', 'email': 'maria.lopez@example.com', 'allergies': ['Latex']}
```

### DICT-B05 · Methods

Print the `.keys()`, `.values()` and `.items()` of `PROVIDERS[0]`.

```python
from amerimed import PROVIDERS
p = PROVIDERS[0]
print(list(p.keys()), list(p.values()), list(p.items()), sep="\n")
```

Output:

```text
['provider_id', 'name', 'specialty', 'department']
[1, 'Dr. Priya Nair', 'Cardiology', 'Heart Center']
[('provider_id', 1), ('name', 'Dr. Priya Nair'), ('specialty', 'Cardiology'), ('department', 'Heart Center')]
```

### DICT-B06 · Methods

Use `.pop("email")` on a copy of `PATIENTS[2]` to remove and return the email, and `.pop("fax", None)` for a missing key.

```python
from amerimed import PATIENTS
p = PATIENTS[2].copy()
print(p.pop("email"), p.pop("fax", None), "email" in p)
```

Output:

```text
aisha.khan@example.com None False
```

### DICT-B07 · Methods

Merge `{"id": 101, "name": "Maria"}` with `{"insurance": "Medicare", "name": "Maria Lopez"}` using `.update()` and using the
`|` operator. Which value of `"name"` wins?

```python
a = {"id": 101, "name": "Maria"}
b = {"insurance": "Medicare", "name": "Maria Lopez"}
print(a | b)
a.update(b)
print(a)  # the right-hand/updating dict wins
```

Output:

```text
{'id': 101, 'name': 'Maria Lopez', 'insurance': 'Medicare'}
{'id': 101, 'name': 'Maria Lopez', 'insurance': 'Medicare'}
```

### DICT-B08 · Accessing elements

Loop through `ICD10_CODES` and print each key and value; then print only the descriptions.

```python
from amerimed import ICD10_CODES
for code, desc in ICD10_CODES.items():
    print(code, "=", desc)
print(list(ICD10_CODES.values()))
```

Output:

```text
E11.9 = Type 2 diabetes
I10 = Hypertension
J45.909 = Asthma
M54.5 = Low back pain
R50.9 = Fever
S52.501A = Wrist fracture
['Type 2 diabetes', 'Hypertension', 'Asthma', 'Low back pain', 'Fever', 'Wrist fracture']
```

### DICT-B09 · Accessing elements

Check whether the keys `"I10"` and `"Z99"` exist in `ICD10_CODES` using `in`.

```python
from amerimed import ICD10_CODES
print("I10" in ICD10_CODES, "Z99" in ICD10_CODES)
```

Output:

```text
True False
```

### DICT-B10 · Creation

Create a dict mapping patient id to name from `PATIENTS` using a `for` loop.

```python
from amerimed import PATIENTS
names = {}
for p in PATIENTS:
    names[p["patient_id"]] = p["name"]
print(names)
```

Output:

```text
{101: 'Maria Lopez', 102: 'James Carter', 103: 'Aisha Khan', 104: 'Robert Chen', 105: 'Emily Davis', 106: 'David Wilson', 107: 'Sofia Rossi', 108: 'Michael Brown'}
```

### DICT-B11 · Comprehensions

Create the same id -> name dict with a dict comprehension, and print `len()` of it.

```python
from amerimed import PATIENTS
names = {p["patient_id"]: p["name"] for p in PATIENTS}
print(names, len(names))
```

Output:

```text
{101: 'Maria Lopez', 102: 'James Carter', 103: 'Aisha Khan', 104: 'Robert Chen', 105: 'Emily Davis', 106: 'David Wilson', 107: 'Sofia Rossi', 108: 'Michael Brown'} 8
```

### DICT-B12 · Nested dictionaries

Create `chart = {"patient": {"id": 101, "name": "Maria"}, "vitals": {"bp": "128/82", "hr": 72}}` and print the name and
the heart rate.

```python
chart = {"patient": {"id": 101, "name": "Maria"}, "vitals": {"bp": "128/82", "hr": 72}}
print(chart["patient"]["name"], chart["vitals"]["hr"])
```

Output:

```text
Maria 72
```

### DICT-B13 · Methods

Use `.setdefault()` to add a `"status": "Active"` key to a copy of `PATIENTS[0]` only if it doesn't exist; call it twice
with different defaults and print the value.

```python
from amerimed import PATIENTS
p = PATIENTS[0].copy()
p.setdefault("status", "Active")
p.setdefault("status", "Inactive")
print(p["status"])
```

Output:

```text
Active
```

### DICT-B14 · Methods

Create a dict with default 0 for each ward with `dict.fromkeys(["ICU", "ER", "Ward"], 0)` and then increase `"ER"` by 3.

```python
census = dict.fromkeys(["ICU", "ER", "Ward"], 0)
census["ER"] += 3
print(census)
```

Output:

```text
{'ICU': 0, 'ER': 3, 'Ward': 0}
```

### DICT-B15 · Modification

Clear a copy of `PROVIDERS[0]` with `.clear()` and print it; use `.popitem()` on another copy and print the removed pair.

```python
from amerimed import PROVIDERS
a = PROVIDERS[0].copy()
a.clear()
b = PROVIDERS[0].copy()
print(a, b.popitem())
```

Output:

```text
{} ('department', 'Heart Center')
```

## Intermediate

### DICT-I01 · Comprehensions

Count encounters per type into a dict with `.get(key, 0) + 1`.

```python
from amerimed import ENCOUNTERS
counts = {}
for e in ENCOUNTERS:
    counts[e["type"]] = counts.get(e["type"], 0) + 1
print(counts)
```

Output:

```text
{'Outpatient': 5, 'Inpatient': 2, 'Emergency': 3}
```

### DICT-I02 · Methods

Group encounter ids by patient into `{patient_id: [encounter_ids]}` using `.setdefault(pid, []).append(...)`.

```python
from amerimed import ENCOUNTERS
groups = {}
for e in ENCOUNTERS:
    groups.setdefault(e["patient_id"], []).append(e["encounter_id"])
print(groups)
```

Output:

```text
{101: [1001, 1004], 102: [1002, 1009], 103: [1003, 1010], 104: [1005], 105: [1006], 106: [1007], 107: [1008]}
```

### DICT-I03 · Accessing elements

Build a lookup dict `providers_by_id` and use it to print each encounter with its provider name (a "join").

```python
from amerimed import ENCOUNTERS, PROVIDERS
providers_by_id = {p["provider_id"]: p for p in PROVIDERS}
for e in ENCOUNTERS:
    print(e["encounter_id"], providers_by_id[e["provider_id"]]["name"])
```

Output:

```text
1001 Dr. Thomas Reed
1002 Dr. Priya Nair
1003 Dr. Laura Kim
1004 Dr. Priya Nair
1005 Dr. Samuel Ortiz
1006 Dr. Thomas Reed
1007 Dr. Priya Nair
1008 Dr. Thomas Reed
1009 Dr. Laura Kim
1010 Dr. Thomas Reed
```

### DICT-I04 · Comprehensions

Invert `ICD10_CODES` (description -> code) with a comprehension, then filter it to descriptions containing `"pain"` or
`"fever"` (case-insensitive).

```python
from amerimed import ICD10_CODES
inv = {desc: code for code, desc in ICD10_CODES.items()}
print({d: c for d, c in inv.items() if any(w in d.lower() for w in ("pain", "fever"))})
```

Output:

```text
{'Low back pain': 'M54.5', 'Fever': 'R50.9'}
```

### DICT-I05 · Comprehensions

Build `{claim_id: collection_rate}` for every claim with a comprehension, rounded to 2 decimals, and keep only claims with a
rate below 0.85.

```python
from amerimed import CLAIMS
rates = {c["claim_id"]: round(c["paid"] / c["billed"], 2) for c in CLAIMS}
print({k: v for k, v in rates.items() if v < 0.85})
```

Output:

```text
{'C-5001': 0.8, 'C-5003': 0.0, 'C-5004': 0.8, 'C-5005': 0.0, 'C-5006': 0.8, 'C-5007': 0.8, 'C-5008': 0.0}
```

### DICT-I06 · Nested dictionaries

Build a nested dict `{state: {insurance: count}}` from PATIENTS and print it.

```python
from amerimed import PATIENTS
out = {}
for p in PATIENTS:
    inner = out.setdefault(p["state"], {})
    inner[p["insurance"]] = inner.get(p["insurance"], 0) + 1
print(out)
```

Output:

```text
{'TX': {'Medicare': 1, 'Aetna': 1}, 'NY': {'Aetna': 1, 'Self-Pay': 1}, 'IL': {'Cigna': 1}, 'CA': {'Medicaid': 1, 'Cigna': 1}, 'FL': {'Medicare': 1}}
```

### DICT-I07 · Methods

Sort a dict of `{patient_id: total_charges}` by value descending and print the top 3 (treat None as 0).

```python
from amerimed import ENCOUNTERS
totals = {}
for e in ENCOUNTERS:
    totals[e["patient_id"]] = totals.get(e["patient_id"], 0) + (e["charge"] or 0)
print(sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:3])
```

Output:

```text
[(104, 8900.0), (102, 6380.0), (106, 2100.0)]
```

### DICT-I08 · Modification

Rename keys in every PATIENTS record (on copies): `patient_id` -> `id`, `dob` -> `date_of_birth`, using a mapping dict
and a comprehension. Print the first converted record.

```python
from amerimed import PATIENTS
rename = {"patient_id": "id", "dob": "date_of_birth"}
converted = [{rename.get(k, k): v for k, v in p.items()} for p in PATIENTS]
print(converted[0])
```

Output:

```text
{'id': 101, 'name': 'Maria Lopez', 'date_of_birth': '1984-03-12', 'gender': 'F', 'state': 'TX', 'region': 'South', 'insurance': 'Medicare', 'phone': '512-555-0101', 'email': 'maria.lopez@example.com'}
```

### DICT-I09 · Accessing elements

Safely read a deep value with chained `.get()` calls: from `chart = {"patient": {"contact": {"phone": None}}}` get
the phone, the email (missing key) and the address city (missing dict), returning `"n/a"` when missing.

```python
chart = {"patient": {"contact": {"phone": None}}}
contact = chart.get("patient", {}).get("contact", {})
print(contact.get("phone") or "n/a", contact.get("email", "n/a"),
      chart.get("patient", {}).get("address", {}).get("city", "n/a"))
```

Output:

```text
n/a n/a n/a
```

### DICT-I10 · Methods

Dict views are live: get `keys = census.keys()`, add a ward, and show the view updated. Use set operations on two dicts'
keys to find wards present in both.

```python
census = {"ICU": 5, "ER": 8}
keys = census.keys()
census["Ward"] = 12
print(list(keys))
yesterday = {"ICU": 4, "Ortho": 3}
print(keys & yesterday.keys(), keys - yesterday.keys())
```

Output:

```text
['ICU', 'ER', 'Ward']
{'ICU'} {'ER', 'Ward'}
```

### DICT-I11 · Comprehensions

Convert `PATIENTS` into a dict of dicts keyed by patient id, keeping only `name`, `state` and `insurance` for each.

```python
from amerimed import PATIENTS
keep = ("name", "state", "insurance")
print({p["patient_id"]: {k: p[k] for k in keep} for p in PATIENTS})
```

Output:

```text
{101: {'name': 'Maria Lopez', 'state': 'TX', 'insurance': 'Medicare'}, 102: {'name': 'James Carter', 'state': 'NY', 'insurance': 'Aetna'}, 103: {'name': 'Aisha Khan', 'state': 'IL', 'insurance': 'Cigna'}, 104: {'name': 'Robert Chen', 'state': 'CA', 'insurance': 'Medicaid'}, 105: {'name': 'Emily Davis', 'state': 'TX', 'insurance': 'Aetna'}, 106: {'name': 'David Wilson', 'state': 'FL', 'insurance': 'Medicare'}, 107: {'name': 'Sofia Rossi', 'state': 'CA', 'insurance': 'Cigna'}, 108: {'name': 'Michael Brown', 'state': 'NY', 'insurance': 'Self-Pay'}}
```

### DICT-I12 · Nested dictionaries

For each patient build a summary dict `{"name":..., "visits": n, "total": x, "types": set}` from ENCOUNTERS. Include
patients with no visits.

```python
from amerimed import ENCOUNTERS, PATIENTS
summary = {p["patient_id"]: {"name": p["name"], "visits": 0, "total": 0.0, "types": set()} for p in PATIENTS}
for e in ENCOUNTERS:
    s = summary[e["patient_id"]]
    s["visits"] += 1
    s["total"] += e["charge"] or 0
    s["types"].add(e["type"])
for pid, s in summary.items():
    print(pid, s)
```

Output:

```text
101 {'name': 'Maria Lopez', 'visits': 2, 'total': 500.0, 'types': {'Outpatient'}}
102 {'name': 'James Carter', 'visits': 2, 'total': 6380.0, 'types': {'Emergency', 'Inpatient'}}
103 {'name': 'Aisha Khan', 'visits': 2, 'total': 1250.5, 'types': {'Outpatient', 'Emergency'}}
104 {'name': 'Robert Chen', 'visits': 1, 'total': 8900.0, 'types': {'Inpatient'}}
105 {'name': 'Emily Davis', 'visits': 1, 'total': 150.0, 'types': {'Outpatient'}}
106 {'name': 'David Wilson', 'visits': 1, 'total': 2100.0, 'types': {'Emergency'}}
107 {'name': 'Sofia Rossi', 'visits': 1, 'total': 210.0, 'types': {'Outpatient'}}
108 {'name': 'Michael Brown', 'visits': 0, 'total': 0.0, 'types': set()}
```

### DICT-I13 · Modification

Remove all keys whose value is None from every PATIENTS record (on copies) using a comprehension. Print records that
lost a key.

```python
from amerimed import PATIENTS
for p in PATIENTS:
    clean = {k: v for k, v in p.items() if v is not None}
    if len(clean) < len(p):
        print(p["patient_id"], sorted(p.keys() - clean.keys()))
```

Output:

```text
104 ['email']
106 ['phone']
```

### DICT-I14 · Creation

Build a dict from two lists with `dict(zip(keys, values))`: keys `["drug", "dose_mg", "days"]`, values `["Metformin", 500, 90]`.
Then build a dict from a list of `(key, value)` tuples.

```python
print(dict(zip(["drug", "dose_mg", "days"], ["Metformin", 500, 90])))
print(dict([("ICU", 5), ("ER", 8)]))
```

Output:

```text
{'drug': 'Metformin', 'dose_mg': 500, 'days': 90}
{'ICU': 5, 'ER': 8}
```

### DICT-I15 · Methods

Find the payer with the highest total paid using `max(totals, key=totals.get)`.

```python
from amerimed import CLAIMS
totals = {}
for c in CLAIMS:
    totals[c["payer"]] = totals.get(c["payer"], 0) + c["paid"]
print(totals, max(totals, key=totals.get))
```

Output:

```text
{'Medicare': 2080.0, 'Aetna': 4980.0, 'Cigna': 0.0, 'Medicaid': 0.0} Aetna
```

## Advanced

### DICT-A01 · Nested dictionaries

Write `deep_get(data, "a.b.0.c", default)` that walks nested dicts and lists using a dotted path (integer parts index lists).
Test it on a FHIR-like patient resource with `name.0.given.0`, `telecom.1.value` and a missing path.

```python
resource = {"resourceType": "Patient", "id": "101",
            "name": [{"family": "Lopez", "given": ["Maria", "Elena"]}],
            "telecom": [{"system": "phone", "value": "512-555-0101"}, {"system": "email", "value": "maria.lopez@example.com"}]}

def deep_get(data, path, default=None):
    for part in path.split("."):
        try:
            data = data[int(part)] if isinstance(data, list) else data[part]
        except (KeyError, IndexError, ValueError, TypeError):
            return default
    return data

print(deep_get(resource, "name.0.given.0"), deep_get(resource, "telecom.1.value"),
      deep_get(resource, "address.0.city", "n/a"))
```

Output:

```text
Maria maria.lopez@example.com n/a
```

### DICT-A02 · Nested dictionaries

Write `deep_merge(base, override)` that merges nested dicts recursively (override wins for leaves, dicts are merged, lists are
replaced) without mutating the inputs. Merge a default hospital config with a site-specific override.

```python
import copy

def deep_merge(base, override):
    out = copy.deepcopy(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out

default = {"er": {"wait_limit": 45, "beds": 20}, "billing": {"currency": "USD", "payers": ["Medicare"]}}
site = {"er": {"beds": 32}, "billing": {"payers": ["Medicare", "Aetna"]}, "name": "AmeriMed Austin"}
print(deep_merge(default, site))
print(default["er"])
```

Output:

```text
{'er': {'wait_limit': 45, 'beds': 32}, 'billing': {'currency': 'USD', 'payers': ['Medicare', 'Aetna']}, 'name': 'AmeriMed Austin'}
{'wait_limit': 45, 'beds': 20}
```

### DICT-A03 · Comprehensions

Flatten a nested dict into dotted keys (`{"vitals.bp.sys": 128, ...}`) and write the reverse `unflatten`. Round-trip a nested
chart dict.

```python
def flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten(v, key + "."))
        else:
            out[key] = v
    return out

def unflatten(flat):
    out = {}
    for key, v in flat.items():
        node = out
        *parents, leaf = key.split(".")
        for p in parents:
            node = node.setdefault(p, {})
        node[leaf] = v
    return out

chart = {"id": 101, "vitals": {"bp": {"sys": 128, "dia": 82}, "hr": 72}, "flags": {"vip": False}}
flat = flatten(chart)
print(flat)
print(unflatten(flat) == chart)
```

Output:

```text
{'id': 101, 'vitals.bp.sys': 128, 'vitals.bp.dia': 82, 'vitals.hr': 72, 'flags.vip': False}
True
```

### DICT-A04 · Methods

Implement an LRU cache for patient lookups using a plain dict (insertion order) with capacity 3: on access move the key to the
end (`pop` + re-insert); when full evict the first key (`next(iter(d))`). Show the evictions for a sequence of lookups.

```python
from amerimed import PATIENTS
db = {p["patient_id"]: p["name"] for p in PATIENTS}
cache, capacity = {}, 3

def lookup(pid):
    if pid in cache:
        cache[pid] = cache.pop(pid)
        return cache[pid], "hit"
    if len(cache) >= capacity:
        evicted = next(iter(cache))
        del cache[evicted]
        print("   evict", evicted)
    cache[pid] = db[pid]
    return cache[pid], "miss"

for pid in [101, 102, 103, 101, 104, 102, 105]:
    print(pid, lookup(pid), list(cache))
```

Output:

```text
101 ('Maria Lopez', 'miss') [101]
102 ('James Carter', 'miss') [101, 102]
103 ('Aisha Khan', 'miss') [101, 102, 103]
101 ('Maria Lopez', 'hit') [102, 103, 101]
   evict 102
104 ('Robert Chen', 'miss') [103, 101, 104]
   evict 103
102 ('James Carter', 'miss') [101, 104, 102]
   evict 101
105 ('Emily Davis', 'miss') [104, 102, 105]
```

### DICT-A05 · Comprehensions

Build a full "patient 360" view: `{patient_id: {"name", "encounters": [{"id", "date", "provider", "claim": {...}|None,
"codes": [...]}], "meds": [...]}}` joining all tables with dict lookups (no nested scans). Print patient 101 with `pprint`.

```python
from pprint import pprint
from amerimed import CLAIMS, DIAGNOSES, ENCOUNTERS, PATIENTS, PRESCRIPTIONS, PROVIDERS
prov = {p["provider_id"]: p["name"] for p in PROVIDERS}
claim = {c["encounter_id"]: {k: c[k] for k in ("claim_id", "status", "paid")} for c in CLAIMS}
codes = {}
for eid, code in DIAGNOSES:
    codes.setdefault(eid, []).append(code)
view = {p["patient_id"]: {"name": p["name"], "encounters": [], "meds": []} for p in PATIENTS}
for e in ENCOUNTERS:
    view[e["patient_id"]]["encounters"].append({"id": e["encounter_id"], "date": e["date"],
                                                "provider": prov[e["provider_id"]],
                                                "claim": claim.get(e["encounter_id"]),
                                                "codes": codes.get(e["encounter_id"], [])})
for r in PRESCRIPTIONS:
    view[r["patient_id"]]["meds"].append(r["drug"])
pprint(view[101], sort_dicts=False)
```

Output:

```text
{'name': 'Maria Lopez',
 'encounters': [{'id': 1001,
                 'date': '2024-01-05',
                 'provider': 'Dr. Thomas Reed',
                 'claim': {'claim_id': 'C-5001',
                           'status': 'Paid',
                           'paid': 144.0},
                 'codes': ['E11.9']},
                {'id': 1004,
                 'date': '2024-02-02',
                 'provider': 'Dr. Priya Nair',
                 'claim': {'claim_id': 'C-5004',
                           'status': 'Paid',
                           'paid': 256.0},
                 'codes': ['I10', 'E11.9']}],
 'meds': ['Metformin', 'Lisinopril']}
```

### DICT-A06 · Methods

Subclass `dict` to create `CaseInsensitiveDict` for HTTP-style headers where `d["Content-Type"]` and `d["content-type"]` hit
the same entry. Override `__setitem__`, `__getitem__`, `__contains__` and `get`.

```python
class CaseInsensitiveDict(dict):
    def __setitem__(self, key, value):
        super().__setitem__(key.lower(), value)

    def __getitem__(self, key):
        return super().__getitem__(key.lower())

    def __contains__(self, key):
        return super().__contains__(key.lower())

    def get(self, key, default=None):
        return super().get(key.lower(), default)

h = CaseInsensitiveDict()
h["Content-Type"] = "application/fhir+json"
print(h["content-type"], "CONTENT-TYPE" in h, h.get("X-Missing", "none"))
```

Output:

```text
application/fhir+json True none
```

### DICT-A07 · Modification

Use `__missing__` to create an auto-vivifying dict (`tree()`), so `t["2024"]["01"]["Emergency"] = 1` works without
setdefault. Fill it with encounter counts by year > month > type and print it as nested plain dicts.

```python
from amerimed import ENCOUNTERS

class Tree(dict):
    def __missing__(self, key):
        self[key] = Tree()
        return self[key]

def plain(d):
    return {k: plain(v) if isinstance(v, dict) else v for k, v in d.items()}

t = Tree()
for e in ENCOUNTERS:
    y, m, _ = e["date"].split("-")
    leaf = t[y][m]
    leaf[e["type"]] = leaf.get(e["type"], 0) + 1
print(plain(t))
```

Output:

```text
{'2024': {'01': {'Outpatient': 1, 'Inpatient': 1, 'Emergency': 1}, '02': {'Outpatient': 2, 'Inpatient': 1}, '03': {'Emergency': 2, 'Outpatient': 2}}}
```

### DICT-A08 · Comprehensions

Create a dict of "dispatch" functions keyed by command name (`"count"`, `"total"`, `"avg"`, `"max"`) that run over the charge
column, and evaluate a list of command strings. Unknown commands should return an error message.

```python
from amerimed import ENCOUNTERS
charges = [e["charge"] for e in ENCOUNTERS if e["charge"] is not None]
commands = {
    "count": lambda xs: len(xs),
    "total": lambda xs: round(sum(xs), 2),
    "avg": lambda xs: round(sum(xs) / len(xs), 2),
    "max": max,
}
for cmd in ["count", "total", "avg", "max", "median"]:
    print(cmd, commands.get(cmd, lambda xs: f"unknown command {cmd!r}")(charges))
```

Output:

```text
count 9
total 19490.5
avg 2165.61
max 8900.0
median unknown command 'median'
```

### DICT-A09 · Nested dictionaries

Compute a diff between two nested configuration dicts and report every changed leaf as `path: old -> new`, plus added and
removed paths.

```python
def walk(d, prefix=""):
    for k, v in d.items():
        if isinstance(v, dict):
            yield from walk(v, f"{prefix}{k}.")
        else:
            yield f"{prefix}{k}", v

old = {"er": {"beds": 20, "wait": 45}, "billing": {"currency": "USD"}, "debug": True}
new = {"er": {"beds": 32, "wait": 45}, "billing": {"currency": "USD", "tax": 0.0825}}
a, b = dict(walk(old)), dict(walk(new))
for path in sorted(a.keys() | b.keys()):
    if path not in b:
        print("removed", path)
    elif path not in a:
        print("added", path, b[path])
    elif a[path] != b[path]:
        print(f"{path}: {a[path]} -> {b[path]}")
```

Output:

```text
added billing.tax 0.0825
removed debug
er.beds: 20 -> 32
```

### DICT-A10 · Methods

Show dict ordering guarantees and equality: two dicts with the same items in different order are `==` but `list(d)` differs.
Then show how `OrderedDict` equality differs, and `move_to_end`.

```python
from collections import OrderedDict
a = {"ICU": 5, "ER": 8}
b = {"ER": 8, "ICU": 5}
print(a == b, list(a), list(b))
oa, ob = OrderedDict(a), OrderedDict(b)
print(oa == ob)
oa.move_to_end("ICU")
print(list(oa))
```

Output:

```text
True ['ICU', 'ER'] ['ER', 'ICU']
False
['ER', 'ICU']
```

### DICT-A11 · Comprehensions

Pivot ENCOUNTERS into `{month: {type: total_charge}}` with every type present in every month (fill 0), using comprehensions
over the distinct months and types.

```python
from amerimed import ENCOUNTERS
months = sorted({e["date"][:7] for e in ENCOUNTERS})
types = sorted({e["type"] for e in ENCOUNTERS})
pivot = {m: {t: sum(e["charge"] or 0 for e in ENCOUNTERS if e["date"][:7] == m and e["type"] == t) for t in types}
         for m in months}
for m, row in pivot.items():
    print(m, row)
```

Output:

```text
2024-01 {'Emergency': 1250.5, 'Inpatient': 5400.0, 'Outpatient': 180.0}
2024-02 {'Emergency': 0, 'Inpatient': 8900.0, 'Outpatient': 470.0}
2024-03 {'Emergency': 3080.0, 'Inpatient': 0, 'Outpatient': 210.0}
```

### DICT-A12 · Accessing elements

Measure dictionary lookup vs list search: find 1,000 patient ids in a list of 20,000 dict records vs a dict index keyed by
id. Print how many times faster the dict is (rounded) — results vary.

```python
import random
import timeit
records = [{"patient_id": i, "name": f"P{i}"} for i in range(20_000)]
index = {r["patient_id"]: r for r in records}
probes = random.sample(range(20_000), 1000)
t_list = timeit.timeit(lambda: [next(r for r in records if r["patient_id"] == p) for p in probes], number=1)
t_dict = timeit.timeit(lambda: [index[p] for p in probes], number=1)
print("dict much faster:", t_list / t_dict > 50)
```

Output:

```text
dict much faster: True
```

### DICT-A13 · Methods

Use `dict.get` with a sentinel object to distinguish "key missing" from "key present with value None" for the email of
patients 103, 104 and a missing key.

```python
from amerimed import PATIENTS
MISSING = object()
for p in (PATIENTS[2], PATIENTS[3]):
    for key in ("email", "fax"):
        v = p.get(key, MISSING)
        state = "missing key" if v is MISSING else "None value" if v is None else "has value"
        print(p["patient_id"], key, state)
```

Output:

```text
103 email has value
103 fax missing key
104 email None value
104 fax missing key
```

### DICT-A14 · Comprehensions

Detect duplicate patients by a normalised key (lower-case name without spaces + dob) using a dict of lists, and print groups
with more than one id. Add a duplicate `{"patient_id": 199, "name": "maria  LOPEZ", "dob": "1984-03-12"}` to test.

```python
from amerimed import PATIENTS
rows = PATIENTS + [{"patient_id": 199, "name": "maria  LOPEZ", "dob": "1984-03-12"}]
groups = {}
for r in rows:
    key = ("".join(r["name"].lower().split()), r["dob"])
    groups.setdefault(key, []).append(r["patient_id"])
print({k: v for k, v in groups.items() if len(v) > 1})
```

Output:

```text
{('marialopez', '1984-03-12'): [101, 199]}
```

### DICT-A15 · Nested dictionaries

Validate a nested JSON-like order against a schema dict `{"patient_id": int, "drug": str, "dose": {"mg": int, "freq": str}}`
recursively; return a list of error paths. Test a good and a bad order.

```python
schema = {"patient_id": int, "drug": str, "dose": {"mg": int, "freq": str}}

def validate(data, schema, path=""):
    errors = []
    for key, expected in schema.items():
        p = f"{path}{key}"
        if key not in data:
            errors.append(f"{p}: missing")
        elif isinstance(expected, dict):
            if isinstance(data[key], dict):
                errors += validate(data[key], expected, p + ".")
            else:
                errors.append(f"{p}: expected object")
        elif not isinstance(data[key], expected):
            errors.append(f"{p}: expected {expected.__name__}, got {type(data[key]).__name__}")
    return errors

print(validate({"patient_id": 101, "drug": "Metformin", "dose": {"mg": 500, "freq": "BID"}}, schema))
print(validate({"patient_id": "101", "dose": {"mg": "500"}}, schema))
```

Output:

```text
[]
['patient_id: expected int, got str', 'drug: missing', 'dose.mg: expected int, got str', 'dose.freq: missing']
```

## Expert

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

```python
def deep_get(d, path, default=None):
    cur = d
    for part in path.split("."):
        try:
            cur = cur[int(part)] if isinstance(cur, list) else cur[part]
        except (KeyError, IndexError, TypeError, ValueError):
            return default
    return cur

def deep_set(d, path, value):
    *parents, last = path.split(".")
    cur = d
    for part in parents:
        if isinstance(cur, list):
            cur = cur[int(part)]
        elif isinstance(cur, dict):
            cur = cur.setdefault(part, {})
        else:
            raise TypeError(f"cannot walk into {type(cur).__name__} at {part!r}")
    if isinstance(cur, list):
        cur[int(last)] = value
    elif isinstance(cur, dict):
        cur[last] = value
    else:
        raise TypeError(f"cannot set {last!r} on {type(cur).__name__}")

def flatten(d, prefix=""):
    out = {}
    items = d.items() if isinstance(d, dict) else enumerate(d)
    for k, v in items:
        key = f"{prefix}{k}"
        if isinstance(v, (dict, list)) and v:
            out.update(flatten(v, key + "."))
        else:
            out[key] = v
    return out

def unflatten(flat):
    out = {}
    for path, value in flat.items():
        deep_set(out, path, value)
    return out

rec = {"patient": {"id": 101, "address": {"state": "TX"}}, "encounters": [{"charge": 180.0}, {"charge": None}]}
assert deep_get(rec, "patient.address.state") == "TX" and deep_get(rec, "encounters.1.charge", 0) is None
assert deep_get(rec, "patient.phone.home", "n/a") == "n/a" and deep_get(rec, "encounters.5.charge", -1) == -1
deep_set(rec, "patient.address.zip", "78701")
assert rec["patient"]["address"]["zip"] == "78701"
try:
    deep_set(rec, "patient.id.x", 1)
    raise AssertionError
except TypeError as e:
    print("TypeError:", e)
flat = flatten(rec)
assert flat["encounters.0.charge"] == 180.0 and flat["patient.address.zip"] == "78701"
assert unflatten(flatten({"a": {"b": 1, "c": {"d": 2}}})) == {"a": {"b": 1, "c": {"d": 2}}}
print(flat)
```

Output:

```text
TypeError: cannot set 'x' on int
{'patient.id': 101, 'patient.address.state': 'TX', 'patient.address.zip': '78701', 'encounters.0.charge': 180.0, 'encounters.1.charge': None}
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

```python
def merge_records(base, *updates, rules):
    merged, seen = dict(base), {}
    for rec in (base, *updates):
        for k, v in rec.items():
            if v is not None and not isinstance(v, list):
                seen.setdefault(k, [])
                if v not in seen[k]:
                    seen[k].append(v)
    for upd in updates:
        for k, v in upd.items():
            if v is None:
                continue
            rule, cur = rules.get(k, "latest"), merged.get(k)
            if cur is None or rule == "latest":
                merged[k] = v
            elif rule == "max":
                merged[k] = max(cur, v)
            elif rule == "union":
                merged[k] = cur + [x for x in v if x not in cur]
            # "keep": leave the first value
    conflicts = {k: vals for k, vals in seen.items() if len(vals) > 1}
    return merged, conflicts

base = {"patient_id": 104, "email": None, "phone": "415-555-0104", "allergies": ["Penicillin"], "weight_kg": 80}
u1 = {"email": "rchen@example.com", "phone": "415-555-9999", "allergies": ["Latex"], "weight_kg": 82}
u2 = {"email": None, "phone": "415-555-1111", "allergies": ["Penicillin", "Sulfa"], "weight_kg": 81}
merged, conflicts = merge_records(base, u1, u2, rules={"phone": "keep", "weight_kg": "max", "allergies": "union"})
print(merged)
print(conflicts)
assert merged == {"patient_id": 104, "email": "rchen@example.com", "phone": "415-555-0104",
                  "allergies": ["Penicillin", "Latex", "Sulfa"], "weight_kg": 82}
assert conflicts == {"phone": ["415-555-0104", "415-555-9999", "415-555-1111"], "weight_kg": [80, 82, 81]}
```

Output:

```text
{'patient_id': 104, 'email': 'rchen@example.com', 'phone': '415-555-0104', 'allergies': ['Penicillin', 'Latex', 'Sulfa'], 'weight_kg': 82}
{'phone': ['415-555-0104', '415-555-9999', '415-555-1111'], 'weight_kg': [80, 82, 81]}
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

```python
from amerimed import PATIENTS, PROVIDERS, ENCOUNTERS, CLAIMS, PRESCRIPTIONS, VITALS, DIAGNOSES, ICD10_CODES

patients = {p["patient_id"]: p for p in PATIENTS}
providers = {p["provider_id"]: p["name"] for p in PROVIDERS}
claims = {c["encounter_id"]: c for c in CLAIMS}
enc_by_patient = {pid: sorted((e for e in ENCOUNTERS if e["patient_id"] == pid), key=lambda e: e["date"])
                  for pid in patients}
dx = {}
for eid, code in DIAGNOSES:
    dx.setdefault(eid, []).append(ICD10_CODES[code])
drugs = {pid: sorted({r["drug"] for r in PRESCRIPTIONS if r["patient_id"] == pid}) for pid in patients}
last_vitals = {v["patient_id"]: v for v in sorted(VITALS, key=lambda v: v["date"])}  # later dates overwrite

def patient_360(pid):
    p, encs = patients[pid], enc_by_patient[pid]
    charged = sum(e["charge"] or 0 for e in encs)
    paid = sum(claims[e["encounter_id"]]["paid"] for e in encs if e["encounter_id"] in claims)
    return {"name": p["name"], "insurance": p["insurance"],
            "encounters": [{"encounter_id": e["encounter_id"], "date": e["date"],
                            "provider": providers[e["provider_id"]],
                            "diagnoses": sorted(dx.get(e["encounter_id"], [])),
                            "claim": claims[e["encounter_id"]]["status"] if e["encounter_id"] in claims
                            else "unbilled"} for e in encs],
            "drugs": drugs[pid], "last_vitals": last_vitals.get(pid), "balance": round(charged - paid, 2)}

p = patient_360(101)
assert p["name"] == "Maria Lopez" and p["drugs"] == ["Lisinopril", "Metformin"]
assert p["encounters"][1] == {"encounter_id": 1004, "date": "2024-02-02", "provider": "Dr. Priya Nair",
                              "diagnoses": ["Hypertension", "Type 2 diabetes"], "claim": "Paid"}
assert p["last_vitals"]["date"] == "2024-02-02" and p["balance"] == 100.0
q = patient_360(103)
assert q["encounters"][-1]["claim"] == "unbilled" and q["balance"] == 1250.5
assert patient_360(108)["encounters"] == [] and patient_360(108)["last_vitals"] is None
import pprint
pprint.pprint(p, width=110, sort_dicts=False)
```

Output:

```text
{'name': 'Maria Lopez',
 'insurance': 'Medicare',
 'encounters': [{'encounter_id': 1001,
                 'date': '2024-01-05',
                 'provider': 'Dr. Thomas Reed',
                 'diagnoses': ['Type 2 diabetes'],
                 'claim': 'Paid'},
                {'encounter_id': 1004,
                 'date': '2024-02-02',
                 'provider': 'Dr. Priya Nair',
                 'diagnoses': ['Hypertension', 'Type 2 diabetes'],
                 'claim': 'Paid'}],
 'drugs': ['Lisinopril', 'Metformin'],
 'last_vitals': {'patient_id': 101,
                 'date': '2024-02-02',
                 'systolic': 135,
                 'diastolic': 85,
                 'heart_rate': 70,
                 'temp_f': 98.4},
 'balance': 100.0}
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

```python
from amerimed import DIAGNOSES, PATIENTS

def invert(d):
    out = {}
    for k, values in d.items():
        for v in values:
            out.setdefault(v, []).append(k)
    return out

def invert_unique(d):
    grouped = invert({k: [v] for k, v in d.items()})
    dupes = sorted(v for v, keys in grouped.items() if len(keys) > 1)
    if dupes:
        raise ValueError(f"duplicate values: {', '.join(dupes)}")
    return {v: keys[0] for v, keys in grouped.items()}

by_enc = {}
for e, c in DIAGNOSES:
    by_enc.setdefault(e, []).append(c)
inv = invert(by_enc)
print(inv)
assert inv["I10"] == [1002, 1004, 1007] and inv["E11.9"] == [1001, 1004]
emails = {p["patient_id"]: p["email"] for p in PATIENTS if p["email"]}
assert invert_unique(emails)["jcarter@example.com"] == 102
try:
    invert_unique({**emails, 999: "jcarter@example.com", 998: "emily.d@example.com"})
    raise AssertionError
except ValueError as e:
    print(e)
    assert "jcarter@example.com" in str(e) and "emily.d@example.com" in str(e)
```

Output:

```text
{'E11.9': [1001, 1004], 'I10': [1002, 1004, 1007], 'R50.9': [1003, 1009], 'S52.501A': [1005], 'J45.909': [1006], 'M54.5': [1008]}
duplicate values: emily.d@example.com, jcarter@example.com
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

```python
class LRUCache:
    def __init__(self, capacity):
        self.capacity, self.data = capacity, {}
        self.hits = self.misses = self.evictions = 0

    def get(self, key):
        if key not in self.data:
            self.misses += 1
            return None
        self.hits += 1
        self.data[key] = self.data.pop(key)  # move to the end (most recent)
        return self.data[key]

    def put(self, key, value):
        if key in self.data:
            self.data.pop(key)
        elif len(self.data) >= self.capacity:
            del self.data[next(iter(self.data))]  # oldest key
            self.evictions += 1
        self.data[key] = value

c = LRUCache(2)
c.put(101, "Maria")
c.put(102, "James")
assert c.get(101) == "Maria"
c.put(103, "Aisha")
assert c.get(102) is None and c.get(103) == "Aisha"
c.put(101, "Maria L.")
assert list(c.data) == [103, 101] and c.evictions == 1
assert (c.hits, c.misses) == (2, 1)
print(c.data, c.hits, c.misses, c.evictions)
```

Output:

```text
{103: 'Aisha', 101: 'Maria L.'} 2 1 1
```
