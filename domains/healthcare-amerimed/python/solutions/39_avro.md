# 39 · Apache Avro Files — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/39_avro.md) · Source: [39_avro.py](39_avro.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
PATIENT_SCHEMA = {
    "type": "record", "name": "Patient", "namespace": "com.amerimed",
    "fields": [
        {"name": "patient_id", "type": "int"},
        {"name": "name", "type": "string"},
        {"name": "dob", "type": "string"},
        {"name": "state", "type": "string"},
        {"name": "insurance", "type": "string"},
        {"name": "email", "type": ["null", "string"], "default": None},
    ],
}


def _schema():
    import json
    return json.dumps(PATIENT_SCHEMA, indent=2)


def _patients():
    from amerimed import PATIENTS
    keep = [f["name"] for f in PATIENT_SCHEMA["fields"]]
    return [{k: p[k] for k in keep} for p in PATIENTS]
```

## Beginner

### AVRO-B01 · Parse a schema

Parse PATIENT_SCHEMA with `fastavro.parse_schema` and print the record's full name and field names.

```python
from fastavro import parse_schema
parsed = parse_schema(PATIENT_SCHEMA)
print(parsed["name"], [f["name"] for f in parsed["fields"]])
```

Output:

```text
com.amerimed.Patient ['patient_id', 'name', 'dob', 'state', 'insurance', 'email']
```

### AVRO-B02 · Write an Avro file

Write the patients (only the schema's fields) to `patients.avro` with `fastavro.writer`. Print the file size (> 0).

```python
import os
from fastavro import parse_schema, writer
with open("patients.avro", "wb") as f:
    writer(f, parse_schema(PATIENT_SCHEMA), _patients())
print(os.path.getsize("patients.avro") > 0)
```

Output:

```text
True
```

### AVRO-B03 · Read an Avro file

Read `patients.avro` with `fastavro.reader` and print each patient's id and name.

```python
from fastavro import parse_schema, reader, writer
with open("patients.avro", "wb") as f:
    writer(f, parse_schema(PATIENT_SCHEMA), _patients())
with open("patients.avro", "rb") as f:
    for rec in reader(f):
        print(rec["patient_id"], rec["name"])
```

Output:

```text
101 Maria Lopez
102 James Carter
103 Aisha Khan
104 Robert Chen
105 Emily Davis
106 David Wilson
107 Sofia Rossi
108 Michael Brown
```

### AVRO-B04 · Embedded schema

Avro files carry their own schema. Read it from the reader (`reader.writer_schema`) and print the field names.

```python
from fastavro import parse_schema, reader, writer
with open("patients.avro", "wb") as f:
    writer(f, parse_schema(PATIENT_SCHEMA), _patients())
with open("patients.avro", "rb") as f:
    r = reader(f)
    print([fld["name"] for fld in r.writer_schema["fields"]])
```

Output:

```text
['patient_id', 'name', 'dob', 'state', 'insurance', 'email']
```

### AVRO-B05 · Nullable fields

Show that `email` can be None because its type is the union `["null", "string"]`. Count patients with a null email after reading the file.

```python
from fastavro import parse_schema, reader, writer
with open("patients.avro", "wb") as f:
    writer(f, parse_schema(PATIENT_SCHEMA), _patients())
with open("patients.avro", "rb") as f:
    print(sum(r["email"] is None for r in reader(f)))
```

Output:

```text
1
```

### AVRO-B06 · Type errors

Try to write a record with `patient_id = "101"` (a string where an int is expected) and catch the error.

```python
import io
from fastavro import parse_schema, writer
bad = {**_patients()[0], "patient_id": "101"}
try:
    writer(io.BytesIO(), parse_schema(PATIENT_SCHEMA), [bad])
except (ValueError, TypeError) as e:
    print(type(e).__name__)
```

Output:

```text
TypeError
```

### AVRO-B07 · Validate before writing

Use `fastavro.validation.validate(record, schema, raise_errors=False)` to check records before writing; test a good and a bad record.

```python
from fastavro import parse_schema
from fastavro.validation import validate
schema = parse_schema(PATIENT_SCHEMA)
good = _patients()[0]
print(validate(good, schema, raise_errors=False), validate({**good, "state": 5}, schema, raise_errors=False))
```

Output:

```text
True False
```

### AVRO-B08 · Claims schema

Write your own Avro schema for CLAIMS (claim_id string, encounter_id int, payer string, billed double, paid double, status string), write
`claims.avro` and read back the total paid.

```python
from fastavro import parse_schema, reader, writer
from amerimed import CLAIMS
schema = {"type": "record", "name": "Claim", "fields": [
    {"name": "claim_id", "type": "string"}, {"name": "encounter_id", "type": "int"}, {"name": "payer", "type": "string"},
    {"name": "billed", "type": "double"}, {"name": "paid", "type": "double"}, {"name": "status", "type": "string"}]}
with open("claims.avro", "wb") as f:
    writer(f, parse_schema(schema), CLAIMS)
with open("claims.avro", "rb") as f:
    print(sum(r["paid"] for r in reader(f)))
```

Output:

```text
7060.0
```

### AVRO-B09 · Enums

Use an Avro `enum` type for claim status (`Paid`, `Denied`, `Pending`) and show writing `"Lost"` fails.

```python
import io
from fastavro import parse_schema, writer
schema = parse_schema({"type": "record", "name": "Status", "fields": [
    {"name": "status", "type": {"type": "enum", "name": "ClaimStatus", "symbols": ["Paid", "Denied", "Pending"]}}]})
writer(io.BytesIO(), schema, [{"status": "Paid"}])
try:
    writer(io.BytesIO(), schema, [{"status": "Lost"}])
except ValueError as e:
    print("ValueError:", str(e)[:50])
```

Output:

```text
ValueError: list.index(x): x not in list
```

### AVRO-B10 · Arrays

Add an `allergies` field of type `{"type": "array", "items": "string"}` to a small patient schema and round-trip two patients.

```python
import io
from fastavro import parse_schema, reader, writer
schema = parse_schema({"type": "record", "name": "P", "fields": [
    {"name": "pid", "type": "int"}, {"name": "allergies", "type": {"type": "array", "items": "string"}}]})
buf = io.BytesIO()
writer(buf, schema, [{"pid": 101, "allergies": ["Latex"]}, {"pid": 102, "allergies": []}])
buf.seek(0)
print(list(reader(buf)))
```

Output:

```text
[{'pid': 101, 'allergies': ['Latex']}, {'pid': 102, 'allergies': []}]
```

### AVRO-B11 · In-memory buffers

Write Avro to an `io.BytesIO` buffer instead of a file and read it back; print the number of records.

```python
import io
from fastavro import parse_schema, reader, writer
buf = io.BytesIO()
writer(buf, parse_schema(PATIENT_SCHEMA), _patients())
buf.seek(0)
print(sum(1 for _ in reader(buf)))
```

Output:

```text
8
```

### AVRO-B12 · Compression codecs

Write the same records with `codec="null"` and `codec="deflate"` and compare sizes (repeat the patients 200 times so compression helps).

```python
import io
from fastavro import parse_schema, writer
rows = _patients() * 200
sizes = {}
for codec in ("null", "deflate"):
    buf = io.BytesIO()
    writer(buf, parse_schema(PATIENT_SCHEMA), rows, codec=codec)
    sizes[codec] = len(buf.getvalue())
print(sizes["deflate"] < sizes["null"], sizes)
```

Output:

```text
True {'null': 89492, 'deflate': 2917}
```

### AVRO-B13 · Metadata

Add custom file metadata (`metadata={"source": "AmeriMed EHR", "exported": "2024-04-01"}`) when writing and read it back with
`reader.metadata`.

```python
import io
from fastavro import parse_schema, reader, writer
buf = io.BytesIO()
writer(buf, parse_schema(PATIENT_SCHEMA), _patients(), metadata={"source": "AmeriMed EHR", "exported": "2024-04-01"})
buf.seek(0)
meta = reader(buf).metadata
print(meta["source"], meta["exported"])
```

Output:

```text
AmeriMed EHR 2024-04-01
```

### AVRO-B14 · Defaults

Show that a field with a `default` can be omitted when the schema is used for reading old data: write records without `email` using a
schema lacking it, then read with PATIENT_SCHEMA as the reader schema.

```python
import io
from fastavro import parse_schema, reader, writer
old_schema = {**PATIENT_SCHEMA, "fields": [f for f in PATIENT_SCHEMA["fields"] if f["name"] != "email"]}
rows = [{k: v for k, v in p.items() if k != "email"} for p in _patients()]
buf = io.BytesIO()
writer(buf, parse_schema(old_schema), rows)
buf.seek(0)
print(next(reader(buf, reader_schema=parse_schema(PATIENT_SCHEMA)))["email"])
```

Output:

```text
None
```

### AVRO-B15 · Counting records

Count records in an Avro file by block using `fastavro.block_reader` (sum `block.num_records`).

```python
import io
from fastavro import block_reader, parse_schema, writer
buf = io.BytesIO()
writer(buf, parse_schema(PATIENT_SCHEMA), _patients() * 50)
buf.seek(0)
print(sum(block.num_records for block in block_reader(buf)))
```

Output:

```text
400
```

## Intermediate

### AVRO-I01 · Logical types

Use logical types: `dob` as `{"type": "int", "logicalType": "date"}` and `billed` as `{"type": "bytes", "logicalType": "decimal", "precision":
10, "scale": 2}`. Write Python `date`/`Decimal` values and read them back as the same types.

```python
import io
from datetime import date
from decimal import Decimal
from fastavro import parse_schema, reader, writer
schema = parse_schema({"type": "record", "name": "Bill", "fields": [
    {"name": "dob", "type": {"type": "int", "logicalType": "date"}},
    {"name": "billed", "type": {"type": "bytes", "logicalType": "decimal", "precision": 10, "scale": 2}}]})
buf = io.BytesIO()
writer(buf, schema, [{"dob": date(1984, 3, 12), "billed": Decimal("1250.50")}])
buf.seek(0)
rec = next(reader(buf))
print(rec, type(rec["dob"]).__name__, type(rec["billed"]).__name__)
```

Output:

```text
{'dob': datetime.date(1984, 3, 12), 'billed': Decimal('1250.50')} date Decimal
```

### AVRO-I02 · Timestamps

Store check-in times with `timestamp-millis` and read them back as timezone-aware UTC datetimes.

```python
import io
from datetime import datetime, timezone
from fastavro import parse_schema, reader, writer
schema = parse_schema({"type": "record", "name": "Checkin", "fields": [
    {"name": "pid", "type": "int"}, {"name": "at", "type": {"type": "long", "logicalType": "timestamp-millis"}}]})
buf = io.BytesIO()
writer(buf, schema, [{"pid": 101, "at": datetime(2024, 3, 1, 14, 30, tzinfo=timezone.utc)}])
buf.seek(0)
print(next(reader(buf))["at"])
```

Output:

```text
2024-03-01 14:30:00+00:00
```

### AVRO-I03 · Nested records

Define a nested schema: `Encounter` with a nested `Provider` record and an optional nested `Claim` record (union with null). Write ENCOUNTERS
joined with PROVIDERS and CLAIMS, then read and print encounters that have a claim with status Denied.

```python
import io
from fastavro import parse_schema, reader, writer
from amerimed import CLAIMS, ENCOUNTERS, PROVIDERS
schema = parse_schema({"type": "record", "name": "Encounter", "fields": [
    {"name": "encounter_id", "type": "int"},
    {"name": "provider", "type": {"type": "record", "name": "Provider", "fields": [
        {"name": "name", "type": "string"}, {"name": "specialty", "type": "string"}]}},
    {"name": "claim", "type": ["null", {"type": "record", "name": "Claim", "fields": [
        {"name": "claim_id", "type": "string"}, {"name": "status", "type": "string"}]}], "default": None}]})
prov = {p["provider_id"]: {"name": p["name"], "specialty": p["specialty"]} for p in PROVIDERS}
claim = {c["encounter_id"]: {"claim_id": c["claim_id"], "status": c["status"]} for c in CLAIMS}
rows = [{"encounter_id": e["encounter_id"], "provider": prov[e["provider_id"]], "claim": claim.get(e["encounter_id"])}
        for e in ENCOUNTERS]
buf = io.BytesIO()
writer(buf, schema, rows)
buf.seek(0)
print([(r["encounter_id"], r["provider"]["name"]) for r in reader(buf) if r["claim"] and r["claim"]["status"] == "Denied"])
```

Output:

```text
[(1003, 'Dr. Laura Kim'), (1009, 'Dr. Laura Kim')]
```

### AVRO-I04 · Maps

Use an Avro `map` type to store lab results per patient (`{"GLU": 105.0, "A1C": 6.1}`) and read them back.

```python
import io
from fastavro import parse_schema, reader, writer
schema = parse_schema({"type": "record", "name": "Labs", "fields": [
    {"name": "pid", "type": "int"}, {"name": "results", "type": {"type": "map", "values": "double"}}]})
buf = io.BytesIO()
writer(buf, schema, [{"pid": 101, "results": {"GLU": 105.0, "A1C": 6.1}}, {"pid": 102, "results": {}}])
buf.seek(0)
print(list(reader(buf)))
```

Output:

```text
[{'pid': 101, 'results': {'GLU': 105.0, 'A1C': 6.1}}, {'pid': 102, 'results': {}}]
```

### AVRO-I05 · Schema generation

Generate an Avro schema automatically from a list of dicts (ENCOUNTERS): map Python types to Avro types and make a field nullable if any value
is None. Write the encounters with the generated schema.

```python
import io
import json
from fastavro import parse_schema, reader, writer
from amerimed import ENCOUNTERS
py_to_avro = {int: "long", float: "double", str: "string", bool: "boolean"}

def generate(name, rows):
    fields = []
    for key in rows[0]:
        types = {type(r[key]) for r in rows}
        base = next(py_to_avro[t] for t in types if t is not type(None))
        field = {"name": key, "type": ["null", base] if type(None) in types else base}
        if type(None) in types:
            field["default"] = None
        fields.append(field)
    return {"type": "record", "name": name, "fields": fields}

schema = generate("Encounter", ENCOUNTERS)
print(json.dumps([f["type"] for f in schema["fields"]]))
buf = io.BytesIO()
writer(buf, parse_schema(schema), ENCOUNTERS)
buf.seek(0)
print(len(list(reader(buf))))
```

Output:

```text
["long", "long", "long", "string", "string", "string", ["null", "double"]]
10
```

### AVRO-I06 · Appending

Append new records to an existing Avro file (open in `"a+b"` mode and call `writer` with the same schema). Read and count afterwards.

```python
from fastavro import parse_schema, reader, writer
schema = parse_schema(PATIENT_SCHEMA)
rows = _patients()
with open("p.avro", "wb") as f:
    writer(f, schema, rows[:4])
with open("p.avro", "a+b") as f:
    writer(f, schema, rows[4:])
with open("p.avro", "rb") as f:
    print(sum(1 for _ in reader(f)))
```

Output:

```text
8
```

### AVRO-I07 · Schemaless records

Use `schemaless_writer`/`schemaless_reader` to serialize a single record without the file header (as message systems like Kafka do) and compare
the byte size with a full Avro file of one record.

```python
import io
from fastavro import parse_schema, schemaless_reader, schemaless_writer, writer
schema = parse_schema(PATIENT_SCHEMA)
rec = _patients()[0]
msg = io.BytesIO()
schemaless_writer(msg, schema, rec)
full = io.BytesIO()
writer(full, schema, [rec])
msg.seek(0)
print(len(msg.getvalue()), len(full.getvalue()), schemaless_reader(msg, schema) == rec)
```

Output:

```text
62 446 True
```

### AVRO-I08 · JSON encoding

Write records with Avro's JSON encoding (`fastavro.json_writer`) so they are human-readable, then read them back with `json_reader`.

```python
import io
from fastavro import json_reader, json_writer, parse_schema
schema = parse_schema(PATIENT_SCHEMA)
buf = io.StringIO()
json_writer(buf, schema, _patients()[:2])
text = buf.getvalue()
print(text.splitlines()[0][:90])
print(len(list(json_reader(io.StringIO(text), schema))))
```

Output:

```text
{"patient_id": 101, "name": "Maria Lopez", "dob": "1984-03-12", "state": "TX", "insurance"
2
```

### AVRO-I09 · Filtering while reading

Read `patients.avro` and write a new file `tx_patients.avro` containing only TX patients, preserving the original schema.

```python
from fastavro import parse_schema, reader, writer
with open("patients.avro", "wb") as f:
    writer(f, parse_schema(PATIENT_SCHEMA), _patients())
with open("patients.avro", "rb") as f:
    r = reader(f)
    schema, rows = r.writer_schema, [rec for rec in r if rec["state"] == "TX"]
with open("tx_patients.avro", "wb") as f:
    writer(f, schema, rows)
with open("tx_patients.avro", "rb") as f:
    print([rec["name"] for rec in reader(f)])
```

Output:

```text
['Maria Lopez', 'Emily Davis']
```

### AVRO-I10 · Converting CSV to Avro

Convert a CSV export of ENCOUNTERS to Avro with proper types (ints, nullable double for charge), then read the Avro and compare with the original
data.

```python
import csv
from fastavro import parse_schema, reader, writer
from amerimed import ENCOUNTERS
with open("enc.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(ENCOUNTERS[0]))
    w.writeheader()
    w.writerows(ENCOUNTERS)
schema = parse_schema({"type": "record", "name": "Encounter", "fields": [
    {"name": "encounter_id", "type": "int"}, {"name": "patient_id", "type": "int"}, {"name": "provider_id", "type": "int"},
    {"name": "date", "type": "string"}, {"name": "type", "type": "string"}, {"name": "status", "type": "string"},
    {"name": "charge", "type": ["null", "double"]}]})
casts = {"encounter_id": int, "patient_id": int, "provider_id": int, "charge": lambda v: float(v) if v else None}
with open("enc.csv", newline="") as f:
    rows = [{k: casts.get(k, str)(v) for k, v in r.items()} for r in csv.DictReader(f)]
with open("enc.avro", "wb") as f:
    writer(f, schema, rows)
with open("enc.avro", "rb") as f:
    print(list(reader(f)) == ENCOUNTERS)
```

Output:

```text
True
```

### AVRO-I11 · Default values in evolution

Add a new field `preferred_language` with default `"en"` to the patient schema (v2). Read v1 data with the v2 reader schema and show the default
is filled in.

```python
import io
from fastavro import parse_schema, reader, writer
v2 = {**PATIENT_SCHEMA, "fields": PATIENT_SCHEMA["fields"] + [{"name": "preferred_language", "type": "string", "default": "en"}]}
buf = io.BytesIO()
writer(buf, parse_schema(PATIENT_SCHEMA), _patients())
buf.seek(0)
print({r["preferred_language"] for r in reader(buf, reader_schema=parse_schema(v2))})
```

Output:

```text
{'en'}
```

### AVRO-I12 · Removing fields

Read v1 data with a reader schema that drops `insurance` and `email` (fields absent from the reader schema are skipped). Print the keys of the
first record.

```python
import io
from fastavro import parse_schema, reader, writer
slim = {**PATIENT_SCHEMA, "fields": [f for f in PATIENT_SCHEMA["fields"] if f["name"] not in ("insurance", "email")]}
buf = io.BytesIO()
writer(buf, parse_schema(PATIENT_SCHEMA), _patients())
buf.seek(0)
print(list(next(reader(buf, reader_schema=parse_schema(slim)))))
```

Output:

```text
['patient_id', 'name', 'dob', 'state']
```

### AVRO-I13 · Incompatible evolution

Show an incompatible change: reading v1 data with a reader schema that adds a REQUIRED field (no default) fails. Catch the error.

```python
import io
from fastavro import parse_schema, reader, writer
bad = {**PATIENT_SCHEMA, "fields": PATIENT_SCHEMA["fields"] + [{"name": "mrn", "type": "string"}]}
buf = io.BytesIO()
writer(buf, parse_schema(PATIENT_SCHEMA), _patients())
buf.seek(0)
try:
    list(reader(buf, reader_schema=parse_schema(bad)))
except Exception as e:
    print(type(e).__name__)
```

Output:

```text
SchemaResolutionError
```

### AVRO-I14 · Aliases

Rename a field from `insurance` to `payer` in the reader schema using `"aliases": ["insurance"]` so old files still map correctly.

```python
import io
from fastavro import parse_schema, reader, writer
fields = [({**f, "name": "payer", "aliases": ["insurance"]} if f["name"] == "insurance" else f) for f in PATIENT_SCHEMA["fields"]]
renamed = {**PATIENT_SCHEMA, "fields": fields}
buf = io.BytesIO()
writer(buf, parse_schema(PATIENT_SCHEMA), _patients())
buf.seek(0)
print([r["payer"] for r in reader(buf, reader_schema=parse_schema(renamed))][:3])
```

Output:

```text
['Medicare', 'Aetna', 'Cigna']
```

### AVRO-I15 · Type promotion

Avro allows promoting `int` -> `long`/`float`/`double` when reading. Write `patient_id` as int and read it with a schema declaring `long`, and
billed written as float read as double.

```python
import io
from fastavro import parse_schema, reader, writer
w_schema = parse_schema({"type": "record", "name": "R", "fields": [{"name": "pid", "type": "int"}, {"name": "amt", "type": "float"}]})
r_schema = parse_schema({"type": "record", "name": "R", "fields": [{"name": "pid", "type": "long"}, {"name": "amt", "type": "double"}]})
buf = io.BytesIO()
writer(buf, w_schema, [{"pid": 101, "amt": 180.5}])
buf.seek(0)
print(next(reader(buf, reader_schema=r_schema)))
```

Output:

```text
{'pid': 101, 'amt': 180.5}
```

## Advanced

### AVRO-A01 · Large files

Write 200,000 synthetic encounter records to Avro with deflate compression using a generator (never building the full list), then stream through
the file computing totals per type. Compare the file size with an equivalent CSV.

```python
import csv
import os
import random
from fastavro import parse_schema, reader, writer
random.seed(11)
schema = parse_schema({"type": "record", "name": "E", "fields": [
    {"name": "id", "type": "long"}, {"name": "type", "type": {"type": "enum", "name": "T", "symbols": ["OP", "IP", "ER"]}},
    {"name": "charge", "type": "double"}]})

def gen():
    for i in range(200_000):
        yield {"id": i, "type": random.choice(["OP", "IP", "ER"]), "charge": round(random.uniform(50, 9000), 2)}

with open("big.avro", "wb") as f:
    writer(f, schema, gen(), codec="deflate")
random.seed(11)
with open("big.csv", "w", newline="") as f:
    csv.writer(f).writerows((r["id"], r["type"], r["charge"]) for r in gen())
totals = {}
with open("big.avro", "rb") as f:
    for r in reader(f):
        totals[r["type"]] = totals.get(r["type"], 0) + r["charge"]
print(sorted(totals), os.path.getsize("big.avro") < os.path.getsize("big.csv"))
```

Output:

```text
['ER', 'IP', 'OP'] True
```

### AVRO-A02 · Schema registry (simulated)

Simulate a schema registry: store schemas by id in a dict, prefix each schemaless message with a 1-byte magic and 4-byte schema id (Confluent
wire format), and write a consumer that looks up the schema id to decode mixed v1/v2 messages.

```python
import io
import struct
from fastavro import parse_schema, schemaless_reader, schemaless_writer
v1 = {"type": "record", "name": "Vital", "fields": [{"name": "pid", "type": "int"}, {"name": "sys", "type": "int"}]}
v2 = {"type": "record", "name": "Vital", "fields": [{"name": "pid", "type": "int"}, {"name": "sys", "type": "int"},
                                                   {"name": "dia", "type": "int", "default": 0}]}
registry = {1: parse_schema(v1), 2: parse_schema(v2)}

def produce(schema_id, record):
    buf = io.BytesIO()
    buf.write(struct.pack(">bI", 0, schema_id))
    schemaless_writer(buf, registry[schema_id], record)
    return buf.getvalue()

def consume(message, reader_id=2):
    magic, schema_id = struct.unpack(">bI", message[:5])
    return schemaless_reader(io.BytesIO(message[5:]), registry[schema_id], registry[reader_id])

msgs = [produce(1, {"pid": 101, "sys": 128}), produce(2, {"pid": 102, "sys": 152, "dia": 95})]
print([consume(m) for m in msgs])
```

Output:

```text
[{'pid': 101, 'sys': 128, 'dia': 0}, {'pid': 102, 'sys': 152, 'dia': 95}]
```

### AVRO-A03 · Compatibility checker

Write a simple backward-compatibility checker for record schemas: a new reader schema is compatible with an old writer schema if every new field
either exists in the old schema (same or promotable type) or has a default. Test 3 candidate schemas.

```python
promotable = {("int", "long"), ("int", "float"), ("int", "double"), ("long", "double"), ("float", "double")}

def compatible(old, new):
    old_fields = {f["name"]: f["type"] for f in old["fields"]}
    problems = []
    for f in new["fields"]:
        names = [f["name"], *f.get("aliases", [])]
        src = next((old_fields[n] for n in names if n in old_fields), None)
        if src is None:
            if "default" not in f:
                problems.append(f"{f['name']}: new field without default")
        elif src != f["type"] and (src, f["type"]) not in promotable:
            problems.append(f"{f['name']}: {src} -> {f['type']} not allowed")
    return problems or "compatible"

old = {"fields": [{"name": "pid", "type": "int"}, {"name": "name", "type": "string"}]}
candidates = [{"fields": [{"name": "pid", "type": "long"}, {"name": "name", "type": "string"},
                          {"name": "lang", "type": "string", "default": "en"}]},
              {"fields": [{"name": "pid", "type": "string"}, {"name": "mrn", "type": "string"}]},
              {"fields": [{"name": "pid", "type": "int"}, {"name": "full_name", "type": "string", "aliases": ["name"]}]}]
for c in candidates:
    print(compatible(old, c))
```

Output:

```text
compatible
['pid: int -> string not allowed', 'mrn: new field without default']
compatible
```

### AVRO-A04 · Partitioned output

Write encounters into partitioned Avro files by month (`year=2024/month=01/part-0.avro`) like a data lake, then read only February by listing
that partition.

```python
from pathlib import Path
from fastavro import parse_schema, reader, writer
from amerimed import ENCOUNTERS
schema = parse_schema({"type": "record", "name": "E", "fields": [
    {"name": "encounter_id", "type": "int"}, {"name": "date", "type": "string"}, {"name": "charge", "type": ["null", "double"]}]})
parts = {}
for e in ENCOUNTERS:
    y, m = e["date"][:4], e["date"][5:7]
    parts.setdefault((y, m), []).append({k: e[k] for k in ("encounter_id", "date", "charge")})
for (y, m), rows in parts.items():
    folder = Path(f"lake/encounters/year={y}/month={m}")
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "part-0.avro", "wb") as f:
        writer(f, schema, rows)
feb = [r for p in Path("lake/encounters/year=2024/month=02").glob("*.avro") for r in reader(open(p, "rb"))]
print(sorted(str(p.parent.relative_to("lake")).replace("\\", "/") for p in Path("lake").rglob("*.avro")))
print([r["encounter_id"] for r in feb])
```

Output:

```text
['encounters/year=2024/month=01', 'encounters/year=2024/month=02', 'encounters/year=2024/month=03']
[1004, 1005, 1006]
```

### AVRO-A05 · Dead-letter handling

When writing a batch, validate each record first; write valid records to `good.avro` and invalid ones (with the error message) to a JSON Lines
dead-letter file. Use a batch with 2 invalid patients.

```python
import json
from fastavro import parse_schema, writer
from fastavro.validation import ValidationError, validate
schema = parse_schema(PATIENT_SCHEMA)
rows = _patients() + [{**_patients()[0], "patient_id": "x"}, {**_patients()[1], "email": 42}]
good, dead = [], []
for r in rows:
    try:
        validate(r, schema)
        good.append(r)
    except ValidationError as e:
        dead.append({"record": r, "error": str(e)[:60]})
with open("good.avro", "wb") as f:
    writer(f, schema, good)
with open("dead.jsonl", "w") as f:
    for d in dead:
        f.write(json.dumps(d) + "\n")
print(len(good), len(dead))
```

Output:

```text
8 2
```

### AVRO-A06 · Avro vs JSON vs Parquet-like

Compare Avro (deflate), JSON Lines and gzip'ed JSON Lines for 50,000 claim records: file size and full-read time. Print the ranking by size.

```python
import gzip
import json
import os
import random
import time
from fastavro import parse_schema, reader, writer
random.seed(4)
rows = [{"claim_id": f"C-{i}", "payer": random.choice(["Aetna", "Cigna", "Medicare"]), "billed": round(random.uniform(50, 5000), 2),
         "status": random.choice(["Paid", "Denied", "Pending"])} for i in range(50_000)]
schema = parse_schema({"type": "record", "name": "C", "fields": [{"name": "claim_id", "type": "string"},
                                                                 {"name": "payer", "type": "string"},
                                                                 {"name": "billed", "type": "double"},
                                                                 {"name": "status", "type": "string"}]})
with open("c.avro", "wb") as f:
    writer(f, schema, rows, codec="deflate")
with open("c.jsonl", "w") as f:
    f.writelines(json.dumps(r) + "\n" for r in rows)
with gzip.open("c.jsonl.gz", "wt") as f:
    f.writelines(json.dumps(r) + "\n" for r in rows)
sizes = {p: os.path.getsize(p) for p in ("c.avro", "c.jsonl", "c.jsonl.gz")}
t = time.perf_counter()
n = sum(1 for _ in reader(open("c.avro", "rb")))
print(sorted(sizes, key=sizes.get), n, time.perf_counter() - t > 0)
```

Output:

```text
['c.jsonl.gz', 'c.avro', 'c.jsonl'] 50000 True
```

### AVRO-A07 · Recursive schemas

Model a referral chain with a recursive Avro schema (`Referral` has an optional `next` field of type `Referral`). Write a chain 101 -> 102 -> 103
and read it back, walking the chain.

```python
import io
from fastavro import parse_schema, reader, writer
schema = parse_schema({"type": "record", "name": "Referral", "fields": [
    {"name": "patient_id", "type": "int"}, {"name": "next", "type": ["null", "Referral"], "default": None}]})
chain = {"patient_id": 101, "next": {"patient_id": 102, "next": {"patient_id": 103, "next": None}}}
buf = io.BytesIO()
writer(buf, schema, [chain])
buf.seek(0)
node, path = next(reader(buf)), []
while node:
    path.append(node["patient_id"])
    node = node["next"]
print(path)
```

Output:

```text
[101, 102, 103]
```

### AVRO-A08 · Union resolution

Use a union of record types (`["Lab", "Vital"]`) for a mixed event stream. Write mixed events and, when reading, use `return_record_name=True`
to know which type each record is.

```python
import io
from fastavro import parse_schema, reader, writer
lab = {"type": "record", "name": "Lab", "fields": [{"name": "test", "type": "string"}, {"name": "value", "type": "double"}]}
vital = {"type": "record", "name": "Vital", "fields": [{"name": "sys", "type": "int"}, {"name": "dia", "type": "int"}]}
schema = parse_schema({"type": "record", "name": "Event", "fields": [
    {"name": "pid", "type": "int"}, {"name": "payload", "type": [lab, vital]}]})
events = [{"pid": 101, "payload": ("Lab", {"test": "GLU", "value": 105.0})},
          {"pid": 102, "payload": ("Vital", {"sys": 152, "dia": 95})}]
buf = io.BytesIO()
writer(buf, schema, events)
buf.seek(0)
for r in reader(buf, return_record_name=True):
    print(r["pid"], r["payload"][0], r["payload"][1])
```

Output:

```text
101 Lab {'test': 'GLU', 'value': 105.0}
102 Vital {'sys': 152, 'dia': 95}
```

### AVRO-A09 · Data quality report

Read an Avro file and produce a column profile: for each field, count of nulls, distinct values and min/max for numeric fields, driven by the
embedded writer schema (no hard-coded field names).

```python
import io
from fastavro import parse_schema, reader, writer
from amerimed import ENCOUNTERS
schema = parse_schema({"type": "record", "name": "E", "fields": [
    {"name": "encounter_id", "type": "int"}, {"name": "type", "type": "string"}, {"name": "charge", "type": ["null", "double"]}]})
buf = io.BytesIO()
writer(buf, schema, [{k: e[k] for k in ("encounter_id", "type", "charge")} for e in ENCOUNTERS])
buf.seek(0)
r = reader(buf)
fields = [f["name"] for f in r.writer_schema["fields"]]
rows = list(r)
for f in fields:
    values = [row[f] for row in rows]
    present = [v for v in values if v is not None]
    nums = [v for v in present if isinstance(v, (int, float))]
    print(f, "nulls", values.count(None), "distinct", len(set(present)), (min(nums), max(nums)) if nums else "")
```

Output:

```text
encounter_id nulls 0 distinct 10 (1001, 1010)
type nulls 0 distinct 3 
charge nulls 1 distinct 9 (150.0, 8900.0)
```

### AVRO-A10 · Merging files with different schemas

Merge two Avro files written with v1 and v2 schemas into one output using the v2 schema as the reader schema for both, so all records share the
newest schema.

```python
from fastavro import parse_schema, reader, writer
v1 = parse_schema(PATIENT_SCHEMA)
v2_dict = {**PATIENT_SCHEMA, "fields": PATIENT_SCHEMA["fields"] + [{"name": "preferred_language", "type": "string", "default": "en"}]}
v2 = parse_schema(v2_dict)
with open("old.avro", "wb") as f:
    writer(f, v1, _patients()[:4])
with open("new.avro", "wb") as f:
    writer(f, v2, [{**p, "preferred_language": "es"} for p in _patients()[4:]])
merged = [r for path in ("old.avro", "new.avro") for r in reader(open(path, "rb"), reader_schema=v2)]
with open("merged.avro", "wb") as f:
    writer(f, v2, merged)
print(len(merged), sorted({r["preferred_language"] for r in merged}))
```

Output:

```text
8 ['en', 'es']
```

### AVRO-A11 · Sync markers and corruption

Avro files contain sync markers between blocks so readers can skip damaged blocks. Write 5 small blocks (`sync_interval` small), corrupt bytes in
the middle of the file, and show that reading fails; then recover the records from intact blocks with `block_reader` and a try/except per block.

```python
import io
from fastavro import block_reader, parse_schema, writer
schema = parse_schema(PATIENT_SCHEMA)
buf = io.BytesIO()
writer(buf, schema, _patients() * 5, sync_interval=200)
data = bytearray(buf.getvalue())
blocks_ok = sum(1 for _ in block_reader(io.BytesIO(bytes(data))))
data[len(data) // 2] ^= 0xFF
recovered, failed = 0, 0
try:
    for block in block_reader(io.BytesIO(bytes(data))):
        try:
            recovered += sum(1 for _ in block)
        except Exception:
            failed += 1
except Exception:
    failed += 1
print(blocks_ok > 1, recovered < len(_patients()) * 5, failed >= 1)
```

Output:

```text
True True True
```

### AVRO-A12 · Typed objects

Map Avro records to dataclasses automatically: generate a dataclass from an Avro record schema with `dataclasses.make_dataclass` (Avro types ->
Python annotations) and convert every record into an instance.

```python
import io
from dataclasses import make_dataclass
from fastavro import parse_schema, reader, writer
avro_to_py = {"int": int, "long": int, "string": str, "double": float, "boolean": bool}

def dataclass_for(schema):
    fields = []
    for f in schema["fields"]:
        t = f["type"]
        py = (avro_to_py[[x for x in t if x != "null"][0]] | None) if isinstance(t, list) else avro_to_py[t]
        fields.append((f["name"], py))
    return make_dataclass(schema["name"], fields)

buf = io.BytesIO()
writer(buf, parse_schema(PATIENT_SCHEMA), _patients())
buf.seek(0)
Patient = dataclass_for(PATIENT_SCHEMA)
objs = [Patient(**r) for r in reader(buf)]
print(objs[0], Patient.__annotations__["email"])
```

Output:

```text
Patient(patient_id=101, name='Maria Lopez', dob='1984-03-12', state='TX', insurance='Medicare', email='maria.lopez@example.com') str | None
```

### AVRO-A13 · Projection performance

Reading with a slim reader schema (only `patient_id` and `state`) should be faster than reading all fields for a large file. Time both on
100,000 records and print whether projection helped (results may vary; Avro is row-oriented, so gains are modest).

```python
import time
from fastavro import parse_schema, reader, writer
rows = _patients() * 12_500
with open("many.avro", "wb") as f:
    writer(f, parse_schema(PATIENT_SCHEMA), rows)
slim = parse_schema({"type": "record", "name": "Patient", "namespace": "com.amerimed",
                     "fields": [{"name": "patient_id", "type": "int"}, {"name": "state", "type": "string"}]})
t0 = time.perf_counter()
full = sum(1 for _ in reader(open("many.avro", "rb")))
t1 = time.perf_counter()
proj = sum(1 for _ in reader(open("many.avro", "rb"), reader_schema=slim))
t2 = time.perf_counter()
print(full == proj == 100_000, "timed:", t1 - t0 > 0 and t2 - t1 > 0)
```

Output:

```text
True timed: True
```

### AVRO-A14 · Change data capture

Model change-data-capture events for the patients table in Avro: each event has `op` (enum insert/update/delete), `ts`, `before` and `after`
(both nullable Patient records). Write a stream of events and replay it to rebuild the final table state.

```python
import io
from fastavro import parse_schema, reader, writer
schema = parse_schema({"type": "record", "name": "PatientChange", "namespace": "com.amerimed", "fields": [
    {"name": "op", "type": {"type": "enum", "name": "Op", "symbols": ["insert", "update", "delete"]}},
    {"name": "ts", "type": "long"},
    {"name": "before", "type": ["null", PATIENT_SCHEMA], "default": None},
    {"name": "after", "type": ["null", "com.amerimed.Patient"], "default": None}]})
p = _patients()
events = [{"op": "insert", "ts": 1, "before": None, "after": p[0]}, {"op": "insert", "ts": 2, "before": None, "after": p[1]},
          {"op": "update", "ts": 3, "before": p[0], "after": {**p[0], "insurance": "Aetna"}},
          {"op": "delete", "ts": 4, "before": p[1], "after": None}]
buf = io.BytesIO()
writer(buf, schema, events)
buf.seek(0)
table = {}
for ev in reader(buf):
    if ev["op"] == "delete":
        table.pop(ev["before"]["patient_id"])
    else:
        table[ev["after"]["patient_id"]] = ev["after"]
print({pid: r["insurance"] for pid, r in table.items()})
```

Output:

```text
{101: 'Aetna'}
```

### AVRO-A15 · Documenting schemas

Add `doc` strings to every field of PATIENT_SCHEMA and generate a Markdown data dictionary (field, type, nullable, default, doc) from the schema.

```python
import json
docs = {"patient_id": "Internal patient number", "name": "Full name", "dob": "Date of birth (ISO)", "state": "US state code",
        "insurance": "Primary payer", "email": "Contact email, optional"}
schema = {**PATIENT_SCHEMA, "fields": [{**f, "doc": docs[f["name"]]} for f in PATIENT_SCHEMA["fields"]]}
print("| Field | Type | Nullable | Default | Description |\n|---|---|---|---|---|")
for f in schema["fields"]:
    t = f["type"]
    nullable = isinstance(t, list) and "null" in t
    base = [x for x in t if x != "null"][0] if isinstance(t, list) else t
    print(f"| {f['name']} | {base} | {'yes' if nullable else 'no'} | {json.dumps(f.get('default', '-'))} | {f['doc']} |")
```

Output:

```text
| Field | Type | Nullable | Default | Description |
|---|---|---|---|---|
| patient_id | int | no | "-" | Internal patient number |
| name | string | no | "-" | Full name |
| dob | string | no | "-" | Date of birth (ISO) |
| state | string | no | "-" | US state code |
| insurance | string | no | "-" | Primary payer |
| email | string | yes | null | Contact email, optional |
```

## Expert

### AVRO-E01 · Schema evolution (reader vs writer schemas)

Version 1 of the encounter schema had `encounter_id`, `patient_id`, `charge` (nullable double) and `type` (enum
Outpatient/Inpatient/Emergency). Version 2: renames `charge` to `amount` (use `aliases`), adds `status` with default
`"Unknown"`, drops `patient_id`, and **adds** enum symbol `Telehealth` with an enum `default` of `"Outpatient"`.
Write ENCOUNTERS with v1, read them with v2 as the reader schema, and show that a file written by v2 containing
`Telehealth` can still be read by a v1 reader thanks to the enum default.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
rows = evolve_v1_to_v2(ENCOUNTERS)
assert rows[0] == {"encounter_id": 1001, "amount": 180.0, "type": "Outpatient", "status": "Unknown"}
assert rows[-1]["amount"] is None and "patient_id" not in rows[0]
assert read_v2_with_v1([{"encounter_id": 2001, "amount": 50.0, "type": "Telehealth", "status": "Open"}]) == \
       [{"encounter_id": 2001, "patient_id": None, "charge": None, "type": "Outpatient"}]
```

```python
import io
import fastavro
from amerimed import ENCOUNTERS

V1 = fastavro.parse_schema({
    "type": "record", "name": "Encounter", "namespace": "amerimed",
    "fields": [{"name": "encounter_id", "type": "int"},
               {"name": "patient_id", "type": ["null", "int"], "default": None},
               {"name": "charge", "type": ["null", "double"], "default": None},
               {"name": "type", "type": {"type": "enum", "name": "EncType",
                                         "symbols": ["Outpatient", "Inpatient", "Emergency"],
                                         "default": "Outpatient"}}]})
V2 = fastavro.parse_schema({
    "type": "record", "name": "Encounter", "namespace": "amerimed",
    "fields": [{"name": "encounter_id", "type": "int"},
               {"name": "amount", "aliases": ["charge"], "type": ["null", "double"], "default": None},
               {"name": "type", "type": {"type": "enum", "name": "EncType",
                                         "symbols": ["Outpatient", "Inpatient", "Emergency", "Telehealth"],
                                         "default": "Outpatient"}},
               {"name": "status", "type": "string", "default": "Unknown"}]})

def roundtrip(writer_schema, reader_schema, records):
    buf = io.BytesIO()
    fastavro.writer(buf, writer_schema, records)
    buf.seek(0)
    return list(fastavro.reader(buf, reader_schema=reader_schema))

def evolve_v1_to_v2(encounters):
    v1_rows = [{k: e[k] for k in ("encounter_id", "patient_id", "charge", "type")} for e in encounters]
    return roundtrip(V1, V2, v1_rows)

def read_v2_with_v1(records):
    return roundtrip(V2, V1, records)

rows = evolve_v1_to_v2(ENCOUNTERS)
print(rows[:2])
assert rows[0] == {"encounter_id": 1001, "amount": 180.0, "type": "Outpatient", "status": "Unknown"}
assert rows[-1]["amount"] is None and "patient_id" not in rows[0]
back = read_v2_with_v1([{"encounter_id": 2001, "amount": 50.0, "type": "Telehealth", "status": "Open"}])
print(back)
assert back == [{"encounter_id": 2001, "patient_id": None, "charge": None, "type": "Outpatient"}]
```

Output:

```text
[{'encounter_id': 1001, 'amount': 180.0, 'type': 'Outpatient', 'status': 'Unknown'}, {'encounter_id': 1002, 'amount': 5400.0, 'type': 'Inpatient', 'status': 'Unknown'}]
[{'encounter_id': 2001, 'type': 'Outpatient', 'patient_id': None, 'charge': None}]
```

### AVRO-E02 · Logical types (decimal, date and timestamp)

Money must not be stored as a float. Write a schema where `billed` and `paid` use the `decimal` logical type
(`bytes`, precision 10, scale 2), `service_date` uses `date` and `loaded_at` uses `timestamp-millis`. Convert CLAIMS
(joined to encounter dates) into records with `Decimal` and `datetime.date` values, write them, read them back and
prove the totals are **exact**. Show what happens when a value has more decimal places than the scale allows.

Acceptance checks:

```python
import datetime as dt
from decimal import Decimal
rows = write_and_read_claims()
assert sum(r["billed"] for r in rows) == Decimal("19280.50") and sum(r["paid"] for r in rows) == Decimal("7060.00")
assert rows[0]["service_date"] == dt.date(2024, 1, 5) and rows[0]["loaded_at"].tzinfo is not None
try:
    write_one({"claim_id": "X", "billed": Decimal("1.005"), "paid": Decimal("0"), "service_date": dt.date(2024, 1, 1),
               "loaded_at": dt.datetime(2024, 1, 1, tzinfo=dt.timezone.utc)}); raise AssertionError
except ValueError:
    pass
```

```python
import datetime as dt
import io
from decimal import Decimal
import fastavro
from amerimed import CLAIMS, ENCOUNTERS

MONEY = {"type": "bytes", "logicalType": "decimal", "precision": 10, "scale": 2}
SCHEMA = fastavro.parse_schema({
    "type": "record", "name": "Claim", "namespace": "amerimed",
    "fields": [{"name": "claim_id", "type": "string"},
               {"name": "billed", "type": MONEY}, {"name": "paid", "type": MONEY},
               {"name": "service_date", "type": {"type": "int", "logicalType": "date"}},
               {"name": "loaded_at", "type": {"type": "long", "logicalType": "timestamp-millis"}}]})

def write_one(record):
    buf = io.BytesIO()
    fastavro.writer(buf, SCHEMA, [record])
    return buf

def write_and_read_claims():
    dates = {e["encounter_id"]: dt.date.fromisoformat(e["date"]) for e in ENCOUNTERS}
    now = dt.datetime(2024, 4, 1, 12, 0, tzinfo=dt.timezone.utc)
    records = [{"claim_id": c["claim_id"], "billed": Decimal(str(c["billed"])).quantize(Decimal("0.01")),
                "paid": Decimal(str(c["paid"])).quantize(Decimal("0.01")),
                "service_date": dates[c["encounter_id"]], "loaded_at": now} for c in CLAIMS]
    buf = io.BytesIO()
    fastavro.writer(buf, SCHEMA, records)
    buf.seek(0)
    return list(fastavro.reader(buf))

rows = write_and_read_claims()
print(rows[0])
assert sum(r["billed"] for r in rows) == Decimal("19280.50") and sum(r["paid"] for r in rows) == Decimal("7060.00")
assert rows[0]["service_date"] == dt.date(2024, 1, 5) and rows[0]["loaded_at"].tzinfo is not None
try:
    write_one({"claim_id": "X", "billed": Decimal("1.005"), "paid": Decimal("0"),
               "service_date": dt.date(2024, 1, 1), "loaded_at": dt.datetime(2024, 1, 1, tzinfo=dt.timezone.utc)})
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
```

Output:

```text
{'claim_id': 'C-5001', 'billed': Decimal('180.00'), 'paid': Decimal('144.00'), 'service_date': datetime.date(2024, 1, 5), 'loaded_at': datetime.datetime(2024, 4, 1, 12, 0, tzinfo=datetime.timezone.utc)}
ValueError: Scale provided in schema does not match the decimal
```

### AVRO-E03 · Writing Avro files (append, codecs and metadata)

Write a nightly job that **appends** each day's encounters to one Avro file (`fastavro.writer` in `"a+b"` mode with the
schema taken from the existing file), uses the `deflate` codec, stores custom metadata (`amerimed.source`,
`amerimed.version`) in the header, and a `sync_interval` small enough to create several blocks. Then read the header
metadata, count blocks with `fastavro.block_reader`, and compare file sizes with codec `null` vs `deflate` for 5,000
repeated encounters.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
info = nightly_append("enc.avro", [ENCOUNTERS[:4], ENCOUNTERS[4:8], ENCOUNTERS[8:]])
assert info["records"] == 10 and info["meta"]["amerimed.source"] == "ehr" and info["codec"] == "deflate"
assert info["blocks"] >= 3
sizes = codec_sizes(ENCOUNTERS * 500)
assert sizes["deflate"] < sizes["null"] / 3
```

```python
import os
import fastavro
from amerimed import ENCOUNTERS

SCHEMA = fastavro.parse_schema({
    "type": "record", "name": "Encounter", "namespace": "amerimed",
    "fields": [{"name": "encounter_id", "type": "int"}, {"name": "patient_id", "type": "int"},
               {"name": "provider_id", "type": "int"}, {"name": "date", "type": "string"},
               {"name": "type", "type": "string"}, {"name": "status", "type": "string"},
               {"name": "charge", "type": ["null", "double"]}]})

def nightly_append(path, batches):
    for i, batch in enumerate(batches):
        if not os.path.exists(path):
            with open(path, "wb") as f:
                fastavro.writer(f, SCHEMA, batch, codec="deflate", sync_interval=200,
                                metadata={"amerimed.source": "ehr", "amerimed.version": "2"})
        else:
            with open(path, "a+b") as f:
                fastavro.writer(f, None, batch, codec="deflate", sync_interval=200)  # schema read from the file
    with open(path, "rb") as f:
        reader = fastavro.reader(f)
        meta, codec = reader.metadata, reader.codec
        records = sum(1 for _ in reader)
    with open(path, "rb") as f:
        blocks = sum(1 for _ in fastavro.block_reader(f))
    return {"records": records, "meta": meta, "codec": codec, "blocks": blocks}

def codec_sizes(records):
    sizes = {}
    for codec in ("null", "deflate"):
        name = f"size_{codec}.avro"
        with open(name, "wb") as f:
            fastavro.writer(f, SCHEMA, records, codec=codec)
        sizes[codec] = os.path.getsize(name)
    return sizes

info = nightly_append("enc.avro", [ENCOUNTERS[:4], ENCOUNTERS[4:8], ENCOUNTERS[8:]])
print(info)
assert info["records"] == 10 and info["meta"]["amerimed.source"] == "ehr" and info["codec"] == "deflate"
assert info["blocks"] >= 3
sizes = codec_sizes(ENCOUNTERS * 500)
print(sizes)
assert sizes["deflate"] < sizes["null"] / 3
```

Output:

```text
{'records': 10, 'meta': {'amerimed.source': 'ehr', 'amerimed.version': '2', 'avro.codec': 'deflate', 'avro.schema': '{"type": "record", "name": "amerimed.Encounter", "fields": [{"name": "encounter_id", "type": "int"}, {"name": "patient_id", "type": "int"}, {"name": "provider_id", "type": "int"}, {"name": "date", "type": "string"}, {"name": "type", "type": "string"}, {"name": "status", "type": "string"}, {"name": "charge", "type": ["null", "double"]}]}'}, 'codec': 'deflate', 'blocks': 3}
{'null': 206163, 'deflate': 4565}
```

### AVRO-E04 · Schema generation (inferring an Avro schema from records)

Write `infer_avro_schema(name, records)` that builds an Avro record schema from Python dicts: `int`/`long` (by range),
`double`, `boolean`, `string`, nullable unions `["null", T]` with `default: null` when any record has `None` (or the
key is missing), nested records for dict values and `{"type": "array", "items": T}` for lists. Validate every input
record against the result with `fastavro.validation.validate_many` and round-trip PATIENTS and a nested document.

Acceptance checks:

```python
from amerimed import PATIENTS
s = infer_avro_schema("Patient", PATIENTS)
fields = {f["name"]: f["type"] for f in s["fields"]}
assert fields["patient_id"] == "int" and fields["email"] == ["null", "string"] and fields["name"] == "string"
doc = [{"id": 1, "tags": ["a", "b"], "address": {"state": "TX", "zip": None}, "big": 2**40}]
s2 = infer_avro_schema("Doc", doc)
f2 = {f["name"]: f["type"] for f in s2["fields"]}
assert f2["tags"] == {"type": "array", "items": "string"} and f2["big"] == "long"
assert f2["address"]["type"] == "record" and roundtrip(s2, doc) == doc and roundtrip(s, PATIENTS) == PATIENTS
```

```python
import io
import fastavro
from fastavro.validation import validate_many
from amerimed import PATIENTS

def avro_type(values, name):
    present = [v for v in values if v is not None]
    nullable = len(present) < len(values)
    if not present:
        t = "string"
    elif all(isinstance(v, bool) for v in present):
        t = "boolean"
    elif all(isinstance(v, int) and not isinstance(v, bool) for v in present):
        t = "int" if all(-2**31 <= v < 2**31 for v in present) else "long"
    elif all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in present):
        t = "double"
    elif all(isinstance(v, dict) for v in present):
        t = infer_avro_schema(name.capitalize(), present)
    elif all(isinstance(v, list) for v in present):
        t = {"type": "array", "items": avro_type([x for v in present for x in v], name + "_item")}
    else:
        t = "string"
    return ["null", t] if nullable else t

def infer_avro_schema(name, records):
    keys = list(dict.fromkeys(k for r in records for k in r))
    fields = []
    for k in keys:
        t = avro_type([r.get(k) for r in records], k)
        field = {"name": k, "type": t}
        if isinstance(t, list) and t[0] == "null":
            field["default"] = None
        fields.append(field)
    return {"type": "record", "name": name, "fields": fields}

def roundtrip(schema, records):
    parsed = fastavro.parse_schema(schema)
    assert validate_many(records, parsed)
    buf = io.BytesIO()
    fastavro.writer(buf, parsed, records)
    buf.seek(0)
    return list(fastavro.reader(buf))

s = infer_avro_schema("Patient", PATIENTS)
fields = {f["name"]: f["type"] for f in s["fields"]}
print(fields)
assert fields["patient_id"] == "int" and fields["email"] == ["null", "string"] and fields["name"] == "string"
doc = [{"id": 1, "tags": ["a", "b"], "address": {"state": "TX", "zip": None}, "big": 2**40}]
s2 = infer_avro_schema("Doc", doc)
f2 = {f["name"]: f["type"] for f in s2["fields"]}
assert f2["tags"] == {"type": "array", "items": "string"} and f2["big"] == "long"
assert f2["address"]["type"] == "record" and roundtrip(s2, doc) == doc and roundtrip(s, PATIENTS) == PATIENTS
```

Output:

```text
{'patient_id': 'int', 'name': 'string', 'dob': 'string', 'gender': 'string', 'state': 'string', 'region': 'string', 'insurance': 'string', 'phone': ['null', 'string'], 'email': ['null', 'string']}
```

### AVRO-E05 · Reading Avro files (projection, filtering and conversion to CSV)

Write `avro_to_csv(avro_path, csv_path, columns, where=None)` that streams an Avro file of encounters, reads **only the
requested columns** by passing a projected reader schema (a subset of fields: Avro skips the others while decoding),
applies an optional predicate, and writes CSV with a header. Return the number of rows written. Also write
`avro_stats(path)` returning the record count, the writer schema's field names and the codec without loading all
records into a list.

Acceptance checks:

```python
write_encounters("enc.avro")
n = avro_to_csv("enc.avro", "open.csv", ["encounter_id", "charge"], where=lambda r: r["charge"] is None or r["charge"] > 1000)
assert n == 5 and open("open.csv").read().splitlines()[:2] == ["encounter_id,charge", "1002,5400.0"]
st = avro_stats("enc.avro")
assert st == {"records": 10, "fields": ["encounter_id", "patient_id", "provider_id", "date", "type", "status", "charge"], "codec": "null"}
```

```python
import csv
import fastavro
from amerimed import ENCOUNTERS

SCHEMA = {"type": "record", "name": "Encounter", "namespace": "amerimed",
          "fields": [{"name": "encounter_id", "type": "int"}, {"name": "patient_id", "type": "int"},
                     {"name": "provider_id", "type": "int"}, {"name": "date", "type": "string"},
                     {"name": "type", "type": "string"}, {"name": "status", "type": "string"},
                     {"name": "charge", "type": ["null", "double"]}]}

def write_encounters(path):
    with open(path, "wb") as f:
        fastavro.writer(f, fastavro.parse_schema(SCHEMA), ENCOUNTERS)

def avro_to_csv(avro_path, csv_path, columns, where=None):
    with open(avro_path, "rb") as f:
        writer_schema = fastavro.reader(f).writer_schema
    projected = {**writer_schema, "fields": [fl for fl in writer_schema["fields"] if fl["name"] in columns]}
    n = 0
    with open(avro_path, "rb") as src, open(csv_path, "w", newline="") as dst:
        w = csv.DictWriter(dst, fieldnames=columns)
        w.writeheader()
        for rec in fastavro.reader(src, reader_schema=projected):
            if where is None or where(rec):
                w.writerow(rec)
                n += 1
    return n

def avro_stats(path):
    with open(path, "rb") as f:
        reader = fastavro.reader(f)
        count = sum(1 for _ in reader)  # streams; nothing is kept
        return {"records": count, "fields": [fl["name"] for fl in reader.writer_schema["fields"]],
                "codec": reader.codec}

write_encounters("enc.avro")
n = avro_to_csv("enc.avro", "open.csv", ["encounter_id", "charge"],
                where=lambda r: r["charge"] is None or r["charge"] > 1000)
print(n, open("open.csv").read())
assert n == 5 and open("open.csv").read().splitlines()[:2] == ["encounter_id,charge", "1002,5400.0"]
st = avro_stats("enc.avro")
assert st == {"records": 10,
              "fields": ["encounter_id", "patient_id", "provider_id", "date", "type", "status", "charge"],
              "codec": "null"}
```

Output:

```text
5 encounter_id,charge
1002,5400.0
1003,1250.5
1005,8900.0
1007,2100.0
1010,
```
