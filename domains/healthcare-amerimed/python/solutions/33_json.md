# 33 · json Module — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/33_json.md) · Source: [33_json.py](33_json.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### JSON-B01 · json.dumps

Convert `PATIENTS[0]` to a JSON string with `json.dumps` and print it and its type.

```python
import json
from amerimed import PATIENTS
s = json.dumps(PATIENTS[0])
print(s, type(s).__name__)
```

Output:

```text
{"patient_id": 101, "name": "Maria Lopez", "dob": "1984-03-12", "gender": "F", "state": "TX", "region": "South", "insurance": "Medicare", "phone": "512-555-0101", "email": "maria.lopez@example.com"} str
```

### JSON-B02 · json.dumps

Pretty-print `PROVIDERS[0]` with `indent=2` and `sort_keys=True`.

```python
import json
from amerimed import PROVIDERS
print(json.dumps(PROVIDERS[0], indent=2, sort_keys=True))
```

Output:

```text
{
  "department": "Heart Center",
  "name": "Dr. Priya Nair",
  "provider_id": 1,
  "specialty": "Cardiology"
}
```

### JSON-B03 · json.loads

Parse the string `'{"claim_id": "C-5001", "paid": 144.0, "status": "Paid"}'` with `json.loads` and print the paid amount.

```python
import json
claim = json.loads('{"claim_id": "C-5001", "paid": 144.0, "status": "Paid"}')
print(claim["paid"], type(claim).__name__)
```

Output:

```text
144.0 dict
```

### JSON-B04 · json.dump

Write CLAIMS to `claims.json` with `json.dump(..., indent=2)` and print the first 3 lines of the file.

```python
import json
from amerimed import CLAIMS
with open("claims.json", "w") as f:
    json.dump(CLAIMS, f, indent=2)
print(open("claims.json").read().splitlines()[:3])
```

Output:

```text
['[', '  {', '    "claim_id": "C-5001",']
```

### JSON-B05 · json.load

Read `claims.json` back with `json.load` and print how many claims are Paid.

```python
import json
from amerimed import CLAIMS
with open("claims.json", "w") as f:
    json.dump(CLAIMS, f)
with open("claims.json") as f:
    claims = json.load(f)
print(sum(c["status"] == "Paid" for c in claims))
```

Output:

```text
5
```

### JSON-B06 · Type mapping

Show how Python types map to JSON: dump `{"none": None, "flag": True, "num": 1.5, "items": (1, 2)}` and load it back. Which type changed?

```python
import json
s = json.dumps({"none": None, "flag": True, "num": 1.5, "items": (1, 2)})
print(s, json.loads(s))  # the tuple came back as a list
```

Output:

```text
{"none": null, "flag": true, "num": 1.5, "items": [1, 2]} {'none': None, 'flag': True, 'num': 1.5, 'items': [1, 2]}
```

### JSON-B07 · json.dumps options

Dump the name `"José Müller"` with default settings and with `ensure_ascii=False`.

```python
import json
print(json.dumps({"name": "José Müller"}), json.dumps({"name": "José Müller"}, ensure_ascii=False))
```

Output:

```text
{"name": "Jos\u00e9 M\u00fcller"} {"name": "José Müller"}
```

### JSON-B08 · json.loads

Parse a JSON array of vitals `'[{"pid": 101, "sys": 128}, {"pid": 102, "sys": 152}]'` and print patients with sys >= 140.

```python
import json
vitals = json.loads('[{"pid": 101, "sys": 128}, {"pid": 102, "sys": 152}]')
print([v["pid"] for v in vitals if v["sys"] >= 140])
```

Output:

```text
[102]
```

### JSON-B09 · Nested JSON

Load a nested JSON patient record and print the city and the first allergy.

```python
import json
text = '{"id": 101, "address": {"city": "Austin", "state": "TX"}, "allergies": ["Latex", "Penicillin"]}'
p = json.loads(text)
print(p["address"]["city"], p["allergies"][0])
```

Output:

```text
Austin Latex
```

### JSON-B10 · Invalid JSON

Catch `json.JSONDecodeError` when parsing `"{'id': 101}"` (single quotes are not valid JSON). Print the error message and position.

```python
import json
try:
    json.loads("{'id': 101}")
except json.JSONDecodeError as e:
    print(e.msg, e.pos)
```

Output:

```text
Expecting property name enclosed in double quotes 1
```

### JSON-B11 · Compact JSON

Produce the most compact JSON for ENCOUNTERS[0] using `separators=(",", ":")` and compare its length with the default.

```python
import json
from amerimed import ENCOUNTERS
print(len(json.dumps(ENCOUNTERS[0])), len(json.dumps(ENCOUNTERS[0], separators=(",", ":"))))
```

Output:

```text
140 127
```

### JSON-B12 · JSON keys

Dump a dict with integer keys `{101: "Maria"}` and load it back. Show the key became a string.

```python
import json
back = json.loads(json.dumps({101: "Maria"}))
print(back, type(list(back)[0]).__name__)
```

Output:

```text
{'101': 'Maria'} str
```

### JSON-B13 · json.dump

Write one JSON file per provider (`provider_<id>.json`) and list the files created.

```python
import json
import os
from amerimed import PROVIDERS
for p in PROVIDERS:
    with open(f"provider_{p['provider_id']}.json", "w") as f:
        json.dump(p, f)
print(sorted(f for f in os.listdir(".") if f.endswith(".json")))
```

Output:

```text
['provider_1.json', 'provider_2.json', 'provider_3.json', 'provider_4.json']
```

### JSON-B14 · JSON from API

Simulate an API response body (a JSON string) for `GET /patients/104` and parse it; print the name and `email or "n/a"`.

```python
import json
from amerimed import PATIENTS
response_body = json.dumps(PATIENTS[3])
patient = json.loads(response_body)
print(patient["name"], patient["email"] or "n/a")
```

Output:

```text
Robert Chen n/a
```

### JSON-B15 · Round trip

Check that `json.loads(json.dumps(CLAIMS)) == CLAIMS` (a round trip keeps simple data intact).

```python
import json
from amerimed import CLAIMS
print(json.loads(json.dumps(CLAIMS)) == CLAIMS)
```

Output:

```text
True
```

## Intermediate

### JSON-I01 · Custom encoder

`json.dumps` fails on `date` and `Decimal`. Show the TypeError, then write a `default=` function that converts dates to ISO strings and
Decimals to strings.

```python
import json
from datetime import date
from decimal import Decimal
record = {"dob": date(1984, 3, 12), "balance": Decimal("36.00")}
try:
    json.dumps(record)
except TypeError as e:
    print("TypeError:", e)

def default(o):
    if isinstance(o, date):
        return o.isoformat()
    if isinstance(o, Decimal):
        return str(o)
    raise TypeError(f"not serializable: {type(o).__name__}")

print(json.dumps(record, default=default))
```

Output:

```text
TypeError: Object of type date is not JSON serializable
{"dob": "1984-03-12", "balance": "36.00"}
```

### JSON-I02 · JSONEncoder subclass

Write `class AmeriMedEncoder(json.JSONEncoder)` handling `date`, `set` (sorted list) and dataclasses (`asdict`). Encode a mixed object.

```python
import json
from dataclasses import asdict, dataclass, is_dataclass
from datetime import date

@dataclass
class Vital:
    pid: int
    sys: int

class AmeriMedEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, date):
            return o.isoformat()
        if isinstance(o, set):
            return sorted(o)
        if is_dataclass(o):
            return asdict(o)
        return super().default(o)

print(json.dumps({"on": date(2024, 3, 1), "flags": {"vip", "dnr"}, "vital": Vital(101, 128)}, cls=AmeriMedEncoder))
```

Output:

```text
{"on": "2024-03-01", "flags": ["dnr", "vip"], "vital": {"pid": 101, "sys": 128}}
```

### JSON-I03 · object_hook

Use `object_hook` in `json.loads` to convert any `"date"` / `"dob"` string fields into `date` objects automatically.

```python
import json
from datetime import date

def hook(d):
    for key in ("date", "dob"):
        if key in d and isinstance(d[key], str):
            d[key] = date.fromisoformat(d[key])
    return d

data = json.loads('[{"pid": 101, "dob": "1984-03-12", "visits": [{"date": "2024-01-05"}]}]', object_hook=hook)
print(data[0]["dob"].year, type(data[0]["visits"][0]["date"]).__name__)
```

Output:

```text
1984 date
```

### JSON-I04 · Precise numbers

Parse money values exactly with `parse_float=Decimal` and sum `[0.1, 0.2]` from JSON correctly.

```python
import json
from decimal import Decimal
data = json.loads('{"payments": [0.1, 0.2]}', parse_float=Decimal)
print(sum(data["payments"]), sum(json.loads('{"payments": [0.1, 0.2]}')["payments"]))
```

Output:

```text
0.3 0.30000000000000004
```

### JSON-I05 · Transforming JSON

Load CLAIMS from JSON, group them by payer into `{payer: [claim_ids]}`, and dump the result with sorted keys.

```python
import json
from amerimed import CLAIMS
claims = json.loads(json.dumps(CLAIMS))
grouped = {}
for c in claims:
    grouped.setdefault(c["payer"], []).append(c["claim_id"])
print(json.dumps(grouped, sort_keys=True))
```

Output:

```text
{"Aetna": ["C-5002", "C-5006", "C-5008"], "Cigna": ["C-5003"], "Medicaid": ["C-5005"], "Medicare": ["C-5001", "C-5004", "C-5007"]}
```

### JSON-I06 · Nested documents

Build a nested JSON document for patient 101: patient fields + `encounters` (each with its claim, or null) + `prescriptions`. Dump with
indent 2 and print the first 12 lines.

```python
import json
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS, PRESCRIPTIONS
claim = {c["encounter_id"]: c for c in CLAIMS}
p = next(x for x in PATIENTS if x["patient_id"] == 101)
doc = {**p, "encounters": [{**e, "claim": claim.get(e["encounter_id"])} for e in ENCOUNTERS if e["patient_id"] == 101],
       "prescriptions": [r for r in PRESCRIPTIONS if r["patient_id"] == 101]}
print("\n".join(json.dumps(doc, indent=2).splitlines()[:12]))
```

Output:

```text
{
  "patient_id": 101,
  "name": "Maria Lopez",
  "dob": "1984-03-12",
  "gender": "F",
  "state": "TX",
  "region": "South",
  "insurance": "Medicare",
  "phone": "512-555-0101",
  "email": "maria.lopez@example.com",
  "encounters": [
    {
```

### JSON-I07 · JSON Lines

Write ENCOUNTERS as JSON Lines (one JSON object per line) to `encounters.jsonl`, then read it back line by line and count Open
encounters.

```python
import json
from amerimed import ENCOUNTERS
with open("encounters.jsonl", "w") as f:
    for e in ENCOUNTERS:
        f.write(json.dumps(e) + "\n")
with open("encounters.jsonl") as f:
    print(sum(json.loads(line)["status"] == "Open" for line in f))
```

Output:

```text
3
```

### JSON-I08 · API response handling

Parse a fake paginated API response `{"data": [...], "page": 1, "next": "/claims?page=2"}`, follow `next` through 3 pages stored in a
dict (simulating HTTP), and collect all claim ids.

```python
import json
from amerimed import CLAIMS
pages = {f"/claims?page={i}": json.dumps({"data": CLAIMS[(i - 1) * 3:i * 3], "page": i,
                                          "next": f"/claims?page={i + 1}" if i < 3 else None}) for i in range(1, 4)}
url, ids = "/claims?page=1", []
while url:
    body = json.loads(pages[url])
    ids += [c["claim_id"] for c in body["data"]]
    url = body["next"]
print(ids)
```

Output:

```text
['C-5001', 'C-5002', 'C-5003', 'C-5004', 'C-5005', 'C-5006', 'C-5007', 'C-5008']
```

### JSON-I09 · Error responses

Handle API error bodies: given responses `{"error": {"code": 404, "message": "patient not found"}}` and a valid patient body, write
`parse_patient(body)` that raises `LookupError` with the API message for errors.

```python
import json

def parse_patient(body):
    data = json.loads(body)
    if "error" in data:
        raise LookupError(f"{data['error']['code']}: {data['error']['message']}")
    return data

for body in ('{"error": {"code": 404, "message": "patient not found"}}', '{"patient_id": 101, "name": "Maria Lopez"}'):
    try:
        print(parse_patient(body)["name"])
    except LookupError as e:
        print("LookupError:", e)
```

Output:

```text
LookupError: 404: patient not found
Maria Lopez
```

### JSON-I10 · Merging JSON files

Write three JSON files with partial patient updates and merge them in filename order into one dict per patient (later files win).

```python
import json
from pathlib import Path
updates = {"01.json": {"101": {"phone": "512-555-0000"}}, "02.json": {"101": {"email": "m@x.com"}, "104": {"email": "r@x.com"}},
           "03.json": {"101": {"phone": "512-555-1111"}}}
for name, data in updates.items():
    Path(name).write_text(json.dumps(data))
merged = {}
for path in sorted(Path(".").glob("*.json")):
    for pid, fields in json.loads(path.read_text()).items():
        merged.setdefault(pid, {}).update(fields)
print(merged)
```

Output:

```text
{'101': {'phone': '512-555-1111', 'email': 'm@x.com'}, '104': {'email': 'r@x.com'}}
```

### JSON-I11 · Searching JSON

Write `find_keys(obj, key)` that recursively finds all values for a key anywhere in nested JSON (dicts and lists). Find every `"code"` in
a FHIR-like bundle.

```python
bundle = {"entry": [{"resource": {"code": {"coding": [{"code": "I10"}, {"code": "E11.9"}]}}},
                    {"resource": {"valueQuantity": {"code": "mg"}, "code": {"coding": [{"code": "R50.9"}]}}}]}

def find_keys(obj, key):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == key and not isinstance(v, (dict, list)):
                yield v
            yield from find_keys(v, key)
    elif isinstance(obj, list):
        for item in obj:
            yield from find_keys(item, key)

print(list(find_keys(bundle, "code")))
```

Output:

```text
['I10', 'E11.9', 'mg', 'R50.9']
```

### JSON-I12 · Config files

Load a JSON config with defaults: read `config.json` if it exists and merge it over a defaults dict; write the effective config back with
indent. Handle a missing file.

```python
import json
import os
defaults = {"er_wait_limit": 45, "max_visitors": 2, "debug": False}

def load_config(path):
    cfg = dict(defaults)
    if os.path.exists(path):
        with open(path) as f:
            cfg.update(json.load(f))
    return cfg

print(load_config("config.json"))
with open("config.json", "w") as f:
    json.dump({"debug": True}, f)
print(load_config("config.json"))
```

Output:

```text
{'er_wait_limit': 45, 'max_visitors': 2, 'debug': False}
{'er_wait_limit': 45, 'max_visitors': 2, 'debug': True}
```

### JSON-I13 · Flattening JSON

Flatten a nested JSON patient record into dotted keys (`address.city`, `allergies.0`) suitable for a CSV export.

```python
def flatten(obj, prefix=""):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            out.update(flatten(v, f"{prefix}{k}."))
        return out
    if isinstance(obj, list):
        out = {}
        for i, v in enumerate(obj):
            out.update(flatten(v, f"{prefix}{i}."))
        return out
    return {prefix[:-1]: obj}

print(flatten({"id": 101, "address": {"city": "Austin", "zip": "78701"}, "allergies": ["Latex", "Penicillin"]}))
```

Output:

```text
{'id': 101, 'address.city': 'Austin', 'address.zip': '78701', 'allergies.0': 'Latex', 'allergies.1': 'Penicillin'}
```

### JSON-I14 · Sorting and filtering JSON

Load ENCOUNTERS from JSON, keep only charges above 1000, sort by charge descending and dump just `id` and `charge` pairs.

```python
import json
from amerimed import ENCOUNTERS
data = json.loads(json.dumps(ENCOUNTERS))
top = sorted((e for e in data if (e["charge"] or 0) > 1000), key=lambda e: e["charge"], reverse=True)
print(json.dumps([{"id": e["encounter_id"], "charge": e["charge"]} for e in top]))
```

Output:

```text
[{"id": 1005, "charge": 8900.0}, {"id": 1002, "charge": 5400.0}, {"id": 1007, "charge": 2100.0}, {"id": 1003, "charge": 1250.5}]
```

### JSON-I15 · NaN and Infinity

Show that `json.dumps(float("nan"))` produces `NaN`, which is NOT valid JSON for strict parsers; use `allow_nan=False` to catch it and
replace NaN with null before dumping.

```python
import json
import math
data = {"avg_hr": float("nan"), "max_hr": 104}
print(json.dumps(data))
try:
    json.dumps(data, allow_nan=False)
except ValueError as e:
    print("ValueError:", e)
print(json.dumps({k: (None if isinstance(v, float) and math.isnan(v) else v) for k, v in data.items()}, allow_nan=False))
```

Output:

```text
{"avg_hr": NaN, "max_hr": 104}
ValueError: Out of range float values are not JSON compliant: nan
{"avg_hr": null, "max_hr": 104}
```

## Advanced

### JSON-A01 · Streaming large JSON

Process a large JSON Lines file (100,000 claims) in a streaming way to compute totals per status without loading everything, and compare
memory peak (tracemalloc) with loading a single big JSON array.

```python
import json
import random
import tracemalloc
random.seed(1)
rows = [{"id": i, "status": random.choice(["Paid", "Denied", "Pending"]), "billed": round(random.uniform(50, 5000), 2)}
        for i in range(100_000)]
with open("big.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
with open("big.json", "w") as f:
    json.dump(rows, f)
del rows

def stream():
    totals = {}
    with open("big.jsonl") as f:
        for line in f:
            r = json.loads(line)
            totals[r["status"]] = totals.get(r["status"], 0) + r["billed"]
    return totals

def whole():
    with open("big.json") as f:
        data = json.load(f)
    totals = {}
    for r in data:
        totals[r["status"]] = totals.get(r["status"], 0) + r["billed"]
    return totals

peaks = []
for fn in (stream, whole):
    tracemalloc.start()
    result = fn()
    peaks.append(tracemalloc.get_traced_memory()[1])
    tracemalloc.stop()
print(sorted(result), "streaming used less memory:", peaks[0] < peaks[1] / 5)
```

Output:

```text
['Denied', 'Paid', 'Pending'] streaming used less memory: True
```

### JSON-A02 · Typed decoding

Decode JSON into dataclasses recursively: `Patient(name, encounters: list[Encounter])`. Write `from_json(cls, data)` that uses
`dataclasses.fields` and type hints to build nested objects.

```python
import json
import typing
from dataclasses import dataclass, fields, is_dataclass

@dataclass
class Encounter:
    encounter_id: int
    type: str

@dataclass
class Patient:
    patient_id: int
    name: str
    encounters: list[Encounter]

def from_json(cls, data):
    hints = typing.get_type_hints(cls)
    kwargs = {}
    for f in fields(cls):
        value, hint = data[f.name], hints[f.name]
        if typing.get_origin(hint) is list and is_dataclass(typing.get_args(hint)[0]):
            value = [from_json(typing.get_args(hint)[0], v) for v in value]
        elif is_dataclass(hint):
            value = from_json(hint, value)
        kwargs[f.name] = value
    return cls(**kwargs)

text = '{"patient_id": 101, "name": "Maria Lopez", "encounters": [{"encounter_id": 1001, "type": "Outpatient"}]}'
p = from_json(Patient, json.loads(text))
print(p, type(p.encounters[0]).__name__)
```

Output:

```text
_.<locals>.Patient(patient_id=101, name='Maria Lopez', encounters=[_.<locals>.Encounter(encounter_id=1001, type='Outpatient')]) Encounter
```

### JSON-A03 · JSON diff

Write `json_diff(a, b, path="")` that returns a list of `(path, old, new)` changes between two JSON documents (dicts, lists, scalars),
and use it on two versions of a patient record.

```python
def json_diff(a, b, path=""):
    if type(a) is not type(b):
        return [(path or "/", a, b)]
    if isinstance(a, dict):
        out = []
        for k in sorted(a.keys() | b.keys()):
            out += json_diff(a.get(k), b.get(k), f"{path}/{k}") if k in a and k in b else [(f"{path}/{k}", a.get(k), b.get(k))]
        return out
    if isinstance(a, list):
        out = [c for i, (x, y) in enumerate(zip(a, b)) for c in json_diff(x, y, f"{path}/{i}")]
        out += [(f"{path}/{i}", None, y) for i, y in enumerate(b[len(a):], len(a))]
        out += [(f"{path}/{i}", x, None) for i, x in enumerate(a[len(b):], len(b))]
        return out
    return [] if a == b else [(path, a, b)]

old = {"id": 101, "phone": "512-555-0101", "allergies": ["Latex"], "address": {"city": "Austin"}}
new = {"id": 101, "phone": "512-555-9999", "allergies": ["Latex", "Sulfa"], "address": {"city": "Dallas"}, "vip": True}
for change in json_diff(old, new):
    print(change)
```

Output:

```text
('/address/city', 'Austin', 'Dallas')
('/allergies/1', None, 'Sulfa')
('/phone', '512-555-0101', '512-555-9999')
('/vip', None, True)
```

### JSON-A04 · JSON Patch

Implement a subset of RFC 6902 JSON Patch (`add`, `remove`, `replace` with `/`-separated paths, `-` to append to a list) and apply a patch
to a patient document.

```python
import copy

def apply_patch(doc, ops):
    doc = copy.deepcopy(doc)
    for op in ops:
        *parents, last = [p for p in op["path"].split("/")[1:]]
        target = doc
        for p in parents:
            target = target[int(p)] if isinstance(target, list) else target[p]
        if isinstance(target, list):
            idx = len(target) if last == "-" else int(last)
            if op["op"] == "add":
                target.insert(idx, op["value"])
            elif op["op"] == "remove":
                del target[idx]
            else:
                target[idx] = op["value"]
        else:
            if op["op"] == "remove":
                del target[last]
            else:
                target[last] = op["value"]
    return doc

doc = {"id": 101, "phone": "512-555-0101", "allergies": ["Latex"]}
patch = [{"op": "replace", "path": "/phone", "value": "512-555-9999"}, {"op": "add", "path": "/allergies/-", "value": "Sulfa"},
         {"op": "add", "path": "/vip", "value": True}, {"op": "remove", "path": "/allergies/0"}]
print(apply_patch(doc, patch), doc)
```

Output:

```text
{'id': 101, 'phone': '512-555-9999', 'allergies': ['Sulfa'], 'vip': True} {'id': 101, 'phone': '512-555-0101', 'allergies': ['Latex']}
```

### JSON-A05 · Canonical JSON and hashing

Create a canonical JSON form (sorted keys, no spaces, UTF-8) so two logically equal records produce the same SHA-256 hash, useful for
change detection and audit trails.

```python
import hashlib
import json

def canonical_hash(obj):
    text = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

a = {"name": "José", "id": 101, "flags": {"vip": False, "dnr": True}}
b = {"flags": {"dnr": True, "vip": False}, "id": 101, "name": "José"}
print(canonical_hash(a) == canonical_hash(b), json.dumps(a) == json.dumps(b))
```

Output:

```text
True False
```

### JSON-A06 · Safe parsing limits

Protect an API from huge or deeply nested JSON: reject bodies larger than 10 KB and nesting deeper than 20 levels (check depth after
parsing with an iterative walk). Test with a normal body, a huge body and a deeply nested one.

```python
import json

def safe_loads(text, max_bytes=10_000, max_depth=20):
    if len(text.encode()) > max_bytes:
        raise ValueError("body too large")
    data = json.loads(text)
    stack = [(data, 1)]
    while stack:
        node, depth = stack.pop()
        if depth > max_depth:
            raise ValueError("nesting too deep")
        children = node.values() if isinstance(node, dict) else node if isinstance(node, list) else []
        stack.extend((c, depth + 1) for c in children)
    return data

for text in ('{"id": 101}', json.dumps({"x": "a" * 20_000}), "[" * 30 + "]" * 30):
    try:
        print("ok", safe_loads(text))
    except ValueError as e:
        print("rejected:", e)
```

Output:

```text
ok {'id': 101}
rejected: body too large
rejected: nesting too deep
```

### JSON-A07 · Versioned documents

Migrate stored JSON documents between schema versions: v1 has `"name": "Maria Lopez"`, v2 splits it into `first`/`last`, v3 renames
`dob` to `birth_date`. Write migration functions chained by version and migrate a v1 document to v3.

```python
import json

def v1_to_v2(d):
    first, last = d.pop("name").split(" ", 1)
    return {**d, "first": first, "last": last, "version": 2}

def v2_to_v3(d):
    d = dict(d)
    d["birth_date"] = d.pop("dob")
    d["version"] = 3
    return d

migrations = {1: v1_to_v2, 2: v2_to_v3}

def migrate(doc, target=3):
    while doc.get("version", 1) < target:
        doc = migrations[doc.get("version", 1)](doc)
    return doc

print(json.dumps(migrate({"version": 1, "id": 101, "name": "Maria Lopez", "dob": "1984-03-12"})))
```

Output:

```text
{"version": 3, "id": 101, "first": "Maria", "last": "Lopez", "birth_date": "1984-03-12"}
```

### JSON-A08 · FHIR-style bundle

Build a FHIR-like `Bundle` JSON containing a `Patient` resource and its `Encounter` resources (with references `"Patient/101"`) from the
amerimed data, then parse it back and resolve each encounter's patient reference.

```python
import json
from amerimed import ENCOUNTERS, PATIENTS
p = PATIENTS[0]
first, last = p["name"].split()
entries = [{"resource": {"resourceType": "Patient", "id": str(p["patient_id"]), "name": [{"family": last, "given": [first]}],
                         "birthDate": p["dob"]}}]
entries += [{"resource": {"resourceType": "Encounter", "id": str(e["encounter_id"]),
                          "subject": {"reference": f"Patient/{e['patient_id']}"}, "period": {"start": e["date"]}}}
            for e in ENCOUNTERS if e["patient_id"] == p["patient_id"]]
text = json.dumps({"resourceType": "Bundle", "type": "collection", "entry": entries})
bundle = json.loads(text)
index = {f"{r['resource']['resourceType']}/{r['resource']['id']}": r["resource"] for r in bundle["entry"]}
for r in bundle["entry"]:
    res = r["resource"]
    if res["resourceType"] == "Encounter":
        print(res["id"], "->", index[res["subject"]["reference"]]["name"][0]["family"])
```

Output:

```text
1001 -> Lopez
1004 -> Lopez
```

### JSON-A09 · Performance

Compare `json.dumps` speed with and without `indent` and `sort_keys` for 20,000 records, and compare output sizes. Print the size
ratio and whether compact dumping was faster.

```python
import json
import timeit
from amerimed import ENCOUNTERS
data = [dict(ENCOUNTERS[i % len(ENCOUNTERS)], n=i) for i in range(20_000)]
compact = json.dumps(data, separators=(",", ":"))
pretty = json.dumps(data, indent=2, sort_keys=True)
t1 = timeit.timeit(lambda: json.dumps(data, separators=(",", ":")), number=3)
t2 = timeit.timeit(lambda: json.dumps(data, indent=2, sort_keys=True), number=3)
print(round(len(pretty) / len(compact), 2), "compact faster:", t1 < t2)
```

Output:

```text
1.4 compact faster: True
```

### JSON-A10 · Partial parsing

Use `json.JSONDecoder().raw_decode` to parse several JSON objects concatenated in one string (some systems send them back-to-back without
separators), with optional whitespace between them.

```python
import json
text = '{"pid": 101, "hr": 72}{"pid": 102, "hr": 88}\n  {"pid": 103, "hr": 104}'
decoder, pos, out = json.JSONDecoder(), 0, []
while pos < len(text):
    while pos < len(text) and text[pos].isspace():
        pos += 1
    if pos == len(text):
        break
    obj, pos = decoder.raw_decode(text, pos)
    out.append(obj)
print(out)
```

Output:

```text
[{'pid': 101, 'hr': 72}, {'pid': 102, 'hr': 88}, {'pid': 103, 'hr': 104}]
```

### JSON-A11 · Redaction

Write `redact(obj, fields)` that returns a deep copy of any JSON-like structure with sensitive fields (`ssn`, `email`, `phone`) replaced by
`"***"` at any depth, and log the redacted paths.

```python
def redact(obj, fields, path="", log=None):
    log = [] if log is None else log
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in fields:
                out[k] = "***"
                log.append(f"{path}/{k}")
            else:
                out[k] = redact(v, fields, f"{path}/{k}", log)[0]
        return out, log
    if isinstance(obj, list):
        return [redact(v, fields, f"{path}/{i}", log)[0] for i, v in enumerate(obj)], log
    return obj, log

doc = {"patient": {"name": "Maria", "ssn": "123-45-6789", "contacts": [{"phone": "512-555-0101"}, {"email": "x@y.com"}]}}
clean, log = redact(doc, {"ssn", "email", "phone"})
print(clean)
print(log)
```

Output:

```text
{'patient': {'name': 'Maria', 'ssn': '***', 'contacts': [{'phone': '***'}, {'email': '***'}]}}
['/patient/ssn', '/patient/contacts/0/phone', '/patient/contacts/1/email']
```

### JSON-A12 · API client wrapper

Write a tiny API client class with a pluggable transport (a function `send(method, path, body) -> (status, text)`). It encodes request
bodies as JSON, decodes responses, raises an `ApiError` with the JSON error message on 4xx/5xx. Test with a fake in-memory transport.

```python
import json
from amerimed import PATIENTS

class ApiError(Exception):
    pass

class Client:
    def __init__(self, send):
        self.send = send

    def request(self, method, path, body=None):
        status, text = self.send(method, path, json.dumps(body) if body is not None else None)
        data = json.loads(text) if text else None
        if status >= 400:
            raise ApiError(f"{status}: {data.get('message') if data else 'error'}")
        return data

db = {p["patient_id"]: dict(p) for p in PATIENTS}  # copies: PATCH must not change the shared data

def fake_send(method, path, body):
    pid = int(path.rsplit("/", 1)[1])
    if method == "GET":
        return (200, json.dumps(db[pid])) if pid in db else (404, json.dumps({"message": "patient not found"}))
    if method == "PATCH":
        db[pid].update(json.loads(body))
        return 200, json.dumps(db[pid])
    return 405, json.dumps({"message": "method not allowed"})

c = Client(fake_send)
print(c.request("GET", "/patients/101")["name"])
print(c.request("PATCH", "/patients/104", {"email": "rchen@example.com"})["email"])
try:
    c.request("GET", "/patients/999")
except ApiError as e:
    print("ApiError:", e)
```

Output:

```text
Maria Lopez
rchen@example.com
ApiError: 404: patient not found
```

### JSON-A13 · Comparing formats

Compare JSON with `pickle` and `csv` for the same CLAIMS data: size on disk, human-readability and type preservation (floats, None,
nested). Print a small comparison.

```python
import csv
import json
import os
import pickle
from amerimed import CLAIMS
with open("c.json", "w") as f:
    json.dump(CLAIMS, f)
with open("c.pkl", "wb") as f:
    pickle.dump(CLAIMS, f)
with open("c.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
    w.writeheader()
    w.writerows(CLAIMS)
with open("c.csv", newline="") as f:
    csv_back = list(csv.DictReader(f))
print({ext: os.path.getsize(f"c.{ext}") for ext in ("json", "pkl", "csv")})
print("json types kept:", json.load(open("c.json")) == CLAIMS, "| pickle:", pickle.load(open("c.pkl", "rb")) == CLAIMS,
      "| csv:", csv_back == CLAIMS, type(csv_back[0]["billed"]).__name__)
```

Output:

```text
{'json': 931, 'pkl': 513, 'csv': 355}
json types kept: True | pickle: True | csv: False str
```

### JSON-A14 · Converting JSON to tables

Convert a nested JSON array of patients-with-encounters into two flat tables (patients, encounters with a `patient_id` foreign key) ready
for CSV/database loading, then rebuild the nested JSON from the tables and check the round trip.

```python
import json
from amerimed import ENCOUNTERS, PATIENTS
nested = [{"patient_id": p["patient_id"], "name": p["name"],
           "encounters": [{"encounter_id": e["encounter_id"], "date": e["date"]}
                          for e in ENCOUNTERS if e["patient_id"] == p["patient_id"]]} for p in PATIENTS[:3]]
doc = json.loads(json.dumps(nested))
patients = [{k: v for k, v in p.items() if k != "encounters"} for p in doc]
encounters = [{**e, "patient_id": p["patient_id"]} for p in doc for e in p["encounters"]]
print(len(patients), len(encounters), encounters[0])
rebuilt = [{**p, "encounters": [{k: v for k, v in e.items() if k != "patient_id"}
                                for e in encounters if e["patient_id"] == p["patient_id"]]} for p in patients]
print(rebuilt == doc)
```

Output:

```text
3 6 {'encounter_id': 1001, 'date': '2024-01-05', 'patient_id': 101}
True
```

### JSON-A15 · Event log

Store an append-only audit log as JSON Lines with a sequence number and a hash chain (each entry includes the previous entry's hash).
Write 4 events, then verify the chain and detect tampering after modifying one line.

```python
import hashlib
import json

def entry_hash(e):
    return hashlib.sha256(json.dumps(e, sort_keys=True).encode()).hexdigest()

prev = "0" * 64
with open("audit.jsonl", "w") as f:
    for seq, event in enumerate(["login nurse01", "view 101", "edit 101 vitals", "logout"], 1):
        entry = {"seq": seq, "event": event, "prev": prev}
        prev = entry_hash(entry)
        f.write(json.dumps(entry) + "\n")

def verify(path):
    prev = "0" * 64
    for line in open(path):
        e = json.loads(line)
        if e["prev"] != prev:
            return f"chain broken at seq {e['seq']}"
        prev = entry_hash(e)
    return "chain ok"

print(verify("audit.jsonl"))
lines = open("audit.jsonl").read().splitlines()
lines[1] = lines[1].replace("view 101", "view 102")
open("audit.jsonl", "w").write("\n".join(lines) + "\n")
print(verify("audit.jsonl"))
```

Output:

```text
chain ok
chain broken at seq 3
```

## Expert

### JSON-E01 · json.dumps (custom encoder) and json.loads (object_hook)

Write a `json.JSONEncoder` subclass that serialises `datetime.date`/`datetime` (ISO strings), `Decimal` (as a string to
keep precision), `set` (sorted list) and dataclasses such as `Visit(encounter_id, charge)`, wrapping each special value as `{"__type__": "date", "value":
...}`. Write the matching `object_hook` decoder so that `loads(dumps(x)) == x` for nested structures. Plain values must
stay plain JSON.

Acceptance checks:

```python
import datetime as dt
from decimal import Decimal
rec = {"patient_id": 101, "dob": dt.date(1984, 3, 12), "seen": dt.datetime(2024, 1, 5, 9, 30),
       "balance": Decimal("100.10"), "codes": {"I10", "E11.9"}, "encounter": Visit(1001, 180.0)}
text = dumps(rec)
assert '"__type__": "decimal", "value": "100.10"' in text and '"value": ["E11.9", "I10"]' in text
assert loads(text) == rec
assert dumps({"a": 1}) == '{"a": 1}'
```

```python
import dataclasses
import datetime as dt
import json
from decimal import Decimal

@dataclasses.dataclass
class Visit:
    encounter_id: int
    charge: float

DATACLASSES = {"Visit": Visit}

class Encoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, dt.datetime):  # check datetime before date: datetime IS a date
            return {"__type__": "datetime", "value": o.isoformat()}
        if isinstance(o, dt.date):
            return {"__type__": "date", "value": o.isoformat()}
        if isinstance(o, Decimal):
            return {"__type__": "decimal", "value": str(o)}
        if isinstance(o, (set, frozenset)):
            return {"__type__": "set", "value": sorted(o)}
        if dataclasses.is_dataclass(o):
            return {"__type__": "dataclass", "class": type(o).__name__, "value": dataclasses.asdict(o)}
        return super().default(o)

def hook(d):
    kind = d.get("__type__")
    if kind == "datetime":
        return dt.datetime.fromisoformat(d["value"])
    if kind == "date":
        return dt.date.fromisoformat(d["value"])
    if kind == "decimal":
        return Decimal(d["value"])
    if kind == "set":
        return set(d["value"])
    if kind == "dataclass":
        return DATACLASSES[d["class"]](**d["value"])
    return d

def dumps(obj):
    return json.dumps(obj, cls=Encoder)

def loads(text):
    return json.loads(text, object_hook=hook)

rec = {"patient_id": 101, "dob": dt.date(1984, 3, 12), "seen": dt.datetime(2024, 1, 5, 9, 30),
       "balance": Decimal("100.10"), "codes": {"I10", "E11.9"}, "encounter": Visit(1001, 180.0)}
text = dumps(rec)
print(text)
assert '"__type__": "decimal", "value": "100.10"' in text and '"value": ["E11.9", "I10"]' in text
assert loads(text) == rec
assert dumps({"a": 1}) == '{"a": 1}'
```

Output:

```text
{"patient_id": 101, "dob": {"__type__": "date", "value": "1984-03-12"}, "seen": {"__type__": "datetime", "value": "2024-01-05T09:30:00"}, "balance": {"__type__": "decimal", "value": "100.10"}, "codes": {"__type__": "set", "value": ["E11.9", "I10"]}, "encounter": {"__type__": "dataclass", "class": "Visit", "value": {"encounter_id": 1001, "charge": 180.0}}}
```

### JSON-E02 · json.load (streaming JSON Lines and error recovery)

Large exports are often JSON Lines (one JSON object per line). Write `read_jsonl(path)` as a generator that yields
`(line_no, record)` and **collects** malformed lines into an errors list (with the `JSONDecodeError` message and column)
instead of stopping, skips blank lines, and handles a UTF-8 BOM. Then write `write_jsonl(path, records)` that writes
compact JSON (`separators=(",", ":")`, `ensure_ascii=False`). Round-trip ENCOUNTERS with two corrupted lines added.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
write_jsonl("enc.jsonl", ENCOUNTERS)
with open("enc.jsonl", "a", encoding="utf-8") as f:
    f.write('{"encounter_id": 1011, "charge": }\n\n{"encounter_id": 1012\n')
errors = []
rows = [r for _, r in read_jsonl("enc.jsonl", errors)]
assert rows == ENCOUNTERS
assert [(e[0], e[1]) for e in errors] == [(11, "Expecting value"), (13, "Expecting ',' delimiter")]
assert open("enc.jsonl", encoding="utf-8").readline().startswith('{"encounter_id":1001,"patient_id":101')
```

```python
import json
from amerimed import ENCOUNTERS

def write_jsonl(path, records):
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, separators=(",", ":"), ensure_ascii=False) + "\n")

def read_jsonl(path, errors):
    with open(path, encoding="utf-8-sig") as f:
        for n, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                yield n, json.loads(line)
            except json.JSONDecodeError as e:
                errors.append((n, e.msg, e.colno))

write_jsonl("enc.jsonl", ENCOUNTERS)
with open("enc.jsonl", "a", encoding="utf-8") as f:
    f.write('{"encounter_id": 1011, "charge": }\n\n{"encounter_id": 1012\n')
errors = []
rows = [r for _, r in read_jsonl("enc.jsonl", errors)]
print(errors)
assert rows == ENCOUNTERS
assert [(e[0], e[1]) for e in errors] == [(11, "Expecting value"), (13, "Expecting ',' delimiter")]
assert open("enc.jsonl", encoding="utf-8").readline().startswith('{"encounter_id":1001,"patient_id":101')
```

Output:

```text
[(11, 'Expecting value', 34), (13, "Expecting ',' delimiter", 1)]
```

### JSON-E03 · JSON from an API (pagination and nested extraction)

A FHIR-like patient API returns pages: `{"entry": [{"resource": {...}}], "link": [{"relation": "next", "url":
"..."}]}`. Write `fetch_all(get_json, url)` that follows `next` links until there is none, guards against an infinite
loop (the same URL twice raises `RuntimeError`), and `flatten_patient(resource)` that extracts
`id, family, given (joined), birthDate, phone (first telecom with system "phone", else None)`. Use a fake `get_json`
built from a dict of URL -> JSON text, so it runs offline: `build_fake_pages()` turns PATIENTS[:5] into FHIR
resources (`name: [{family, given: [...]}]`, `telecom: [{system, value}]`) split into pages of 2, 2 and 1.

Acceptance checks:

```python
import json
pages = build_fake_pages()
rows = [flatten_patient(r) for r in fetch_all(lambda u: json.loads(pages[u]), "/Patient?page=1")]
assert [r["id"] for r in rows] == ["101", "102", "103", "104", "105"]
assert rows[0] == {"id": "101", "family": "Lopez", "given": "Maria", "birthDate": "1984-03-12", "phone": "512-555-0101"}
loop = {"/a": json.dumps({"entry": [], "link": [{"relation": "next", "url": "/a"}]})}
try:
    list(fetch_all(lambda u: json.loads(loop[u]), "/a")); raise AssertionError
except RuntimeError:
    pass
```

```python
import json
from amerimed import PATIENTS

def to_fhir(p):
    given, family = p["name"].rsplit(" ", 1)
    telecom = [{"system": "email", "value": p["email"]}] if p["email"] else []
    if p["phone"]:
        telecom.append({"system": "phone", "value": p["phone"]})
    return {"resourceType": "Patient", "id": str(p["patient_id"]),
            "name": [{"family": family, "given": given.split()}], "birthDate": p["dob"], "telecom": telecom}

def build_fake_pages():
    chunks = [PATIENTS[0:2], PATIENTS[2:4], PATIENTS[4:5]]
    pages = {}
    for i, chunk in enumerate(chunks, 1):
        link = [{"relation": "self", "url": f"/Patient?page={i}"}]
        if i < len(chunks):
            link.append({"relation": "next", "url": f"/Patient?page={i + 1}"})
        pages[f"/Patient?page={i}"] = json.dumps({"entry": [{"resource": to_fhir(p)} for p in chunk],
                                                  "link": link})
    return pages

def fetch_all(get_json, url):
    seen = set()
    while url:
        if url in seen:
            raise RuntimeError(f"pagination loop at {url}")
        seen.add(url)
        page = get_json(url)
        for entry in page.get("entry", []):
            yield entry["resource"]
        url = next((l["url"] for l in page.get("link", []) if l.get("relation") == "next"), None)

def flatten_patient(resource):
    name = (resource.get("name") or [{}])[0]
    phone = next((t["value"] for t in resource.get("telecom", []) if t.get("system") == "phone"), None)
    return {"id": resource["id"], "family": name.get("family"), "given": " ".join(name.get("given", [])),
            "birthDate": resource.get("birthDate"), "phone": phone}

pages = build_fake_pages()
rows = [flatten_patient(r) for r in fetch_all(lambda u: json.loads(pages[u]), "/Patient?page=1")]
for r in rows:
    print(r)
assert [r["id"] for r in rows] == ["101", "102", "103", "104", "105"]
assert rows[0] == {"id": "101", "family": "Lopez", "given": "Maria", "birthDate": "1984-03-12",
                   "phone": "512-555-0101"}
loop = {"/a": json.dumps({"entry": [], "link": [{"relation": "next", "url": "/a"}]})}
try:
    list(fetch_all(lambda u: json.loads(loop[u]), "/a"))
    raise AssertionError
except RuntimeError as e:
    print("RuntimeError:", e)
```

Output:

```text
{'id': '101', 'family': 'Lopez', 'given': 'Maria', 'birthDate': '1984-03-12', 'phone': '512-555-0101'}
{'id': '102', 'family': 'Carter', 'given': 'James', 'birthDate': '1959-11-02', 'phone': '212-555-0102'}
{'id': '103', 'family': 'Khan', 'given': 'Aisha', 'birthDate': '1992-07-25', 'phone': '312-555-0103'}
{'id': '104', 'family': 'Chen', 'given': 'Robert', 'birthDate': '1975-01-30', 'phone': '415-555-0104'}
{'id': '105', 'family': 'Davis', 'given': 'Emily', 'birthDate': '2001-09-14', 'phone': '713-555-0105'}
RuntimeError: pagination loop at /a
```

### JSON-E04 · json.dump (diffing two JSON documents)

Write `json_diff(a, b, path="")` that compares two parsed JSON documents and returns a list of changes
`("added"|"removed"|"changed", "json.path", old, new)` with paths like `patients[2].email`. Lists are compared by
position, except when every element is a dict with an `"id"` key: then match elements by id (so a reordered list is not
a change). Use it to compare yesterday's and today's patient export.

Acceptance checks:

```python
old = {"patients": [{"id": 101, "email": "m@x.com", "tags": ["a"]}, {"id": 102, "email": None}], "version": 1}
new = {"patients": [{"id": 102, "email": "j@x.com"}, {"id": 101, "email": "m@x.com", "tags": ["a", "b"]},
                    {"id": 103, "email": None}], "version": 2}
assert json_diff(old, new) == [
    ("added", "patients[id=101].tags[1]", None, "b"),
    ("changed", "patients[id=102].email", None, "j@x.com"),
    ("added", "patients[id=103]", None, {"id": 103, "email": None}),
    ("changed", "version", 1, 2)]
assert json_diff(new, new) == []
```

```python
def json_diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in list(a) + [k for k in b if k not in a]:
            p = f"{path}.{k}" if path else k
            if k not in b:
                out.append(("removed", p, a[k], None))
            elif k not in a:
                out.append(("added", p, None, b[k]))
            else:
                out += json_diff(a[k], b[k], p)
        return out
    if isinstance(a, list) and isinstance(b, list):
        keyed = all(isinstance(x, dict) and "id" in x for x in a + b) and (a or b)
        if keyed:
            ia, ib = {x["id"]: x for x in a}, {x["id"]: x for x in b}
            out = []
            for k in sorted(ia.keys() | ib.keys()):
                p = f"{path}[id={k}]"
                if k not in ib:
                    out.append(("removed", p, ia[k], None))
                elif k not in ia:
                    out.append(("added", p, None, ib[k]))
                else:
                    out += json_diff(ia[k], ib[k], p)
            return out
        out = []
        for i in range(max(len(a), len(b))):
            p = f"{path}[{i}]"
            if i >= len(b):
                out.append(("removed", p, a[i], None))
            elif i >= len(a):
                out.append(("added", p, None, b[i]))
            else:
                out += json_diff(a[i], b[i], p)
        return out
    return [] if a == b and type(a) is type(b) else [("changed", path, a, b)]

old = {"patients": [{"id": 101, "email": "m@x.com", "tags": ["a"]}, {"id": 102, "email": None}], "version": 1}
new = {"patients": [{"id": 102, "email": "j@x.com"}, {"id": 101, "email": "m@x.com", "tags": ["a", "b"]},
                    {"id": 103, "email": None}], "version": 2}
changes = json_diff(old, new)
for c in changes:
    print(c)
assert changes == [
    ("added", "patients[id=101].tags[1]", None, "b"),
    ("changed", "patients[id=102].email", None, "j@x.com"),
    ("added", "patients[id=103]", None, {"id": 103, "email": None}),
    ("changed", "version", 1, 2)]
assert json_diff(new, new) == []
```

Output:

```text
('added', 'patients[id=101].tags[1]', None, 'b')
('changed', 'patients[id=102].email', None, 'j@x.com')
('added', 'patients[id=103]', None, {'id': 103, 'email': None})
('changed', 'version', 1, 2)
```

### JSON-E05 · json.dumps (canonical JSON and signing)

Two systems must agree that a claim document has not been altered. Write `canonical(obj)` producing **canonical JSON**
(sorted keys, no spaces, UTF-8, no NaN/Infinity allowed: `allow_nan=False`) and `sign(obj, key)` / `verify(obj, sig,
key)` using HMAC-SHA256 over the canonical bytes. Show that key order and whitespace do not change the signature but
any value change does, and that `float("nan")` is rejected.

Acceptance checks:

```python
from amerimed import CLAIMS
key = b"shared-secret"
sig = sign(CLAIMS[0], key)
reordered = dict(reversed(list(CLAIMS[0].items())))
assert canonical(reordered) == canonical(CLAIMS[0]) and verify(reordered, sig, key)
assert not verify({**CLAIMS[0], "paid": 145.0}, sig, key)
assert canonical({"b": 1, "a": "é"}) == '{"a":"é","b":1}'.encode()
try:
    canonical({"x": float("nan")}); raise AssertionError
except ValueError:
    pass
```

```python
import hashlib
import hmac
import json
from amerimed import CLAIMS

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")

def sign(obj, key):
    return hmac.new(key, canonical(obj), hashlib.sha256).hexdigest()

def verify(obj, signature, key):
    return hmac.compare_digest(sign(obj, key), signature)

key = b"shared-secret"
sig = sign(CLAIMS[0], key)
reordered = dict(reversed(list(CLAIMS[0].items())))
assert canonical(reordered) == canonical(CLAIMS[0]) and verify(reordered, sig, key)
assert not verify({**CLAIMS[0], "paid": 145.0}, sig, key)
assert canonical({"b": 1, "a": "é"}) == '{"a":"é","b":1}'.encode()
try:
    canonical({"x": float("nan")})
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
print(canonical(CLAIMS[0]).decode(), sig[:16] + "...")
```

Output:

```text
ValueError: Out of range float values are not JSON compliant: nan
{"billed":180.0,"claim_id":"C-5001","encounter_id":1001,"paid":144.0,"payer":"Medicare","status":"Paid"} 29641a66a35bf547...
```
