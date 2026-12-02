# 33 · json Module

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/json](https://github.com/tinitiateprime/python/tree/main/python-libraries/json)

Subtopics: json.dumps (to string), json.dump (to file), json.loads (from string), json.load (from file) and JSON from an API. API answers use a local fake response so they run offline.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### JSON-B01 · json.dumps

Convert `PATIENTS[0]` to a JSON string with `json.dumps` and print it and its type.

### JSON-B02 · json.dumps

Pretty-print `PROVIDERS[0]` with `indent=2` and `sort_keys=True`.

### JSON-B03 · json.loads

Parse the string `'{"claim_id": "C-5001", "paid": 144.0, "status": "Paid"}'` with `json.loads` and print the paid amount.

### JSON-B04 · json.dump

Write CLAIMS to `claims.json` with `json.dump(..., indent=2)` and print the first 3 lines of the file.

### JSON-B05 · json.load

Read `claims.json` back with `json.load` and print how many claims are Paid.

### JSON-B06 · Type mapping

Show how Python types map to JSON: dump `{"none": None, "flag": True, "num": 1.5, "items": (1, 2)}` and load it back. Which type changed?

### JSON-B07 · json.dumps options

Dump the name `"José Müller"` with default settings and with `ensure_ascii=False`.

### JSON-B08 · json.loads

Parse a JSON array of vitals `'[{"pid": 101, "sys": 128}, {"pid": 102, "sys": 152}]'` and print patients with sys >= 140.

### JSON-B09 · Nested JSON

Load a nested JSON patient record and print the city and the first allergy.

### JSON-B10 · Invalid JSON

Catch `json.JSONDecodeError` when parsing `"{'id': 101}"` (single quotes are not valid JSON). Print the error message and position.

### JSON-B11 · Compact JSON

Produce the most compact JSON for ENCOUNTERS[0] using `separators=(",", ":")` and compare its length with the default.

### JSON-B12 · JSON keys

Dump a dict with integer keys `{101: "Maria"}` and load it back. Show the key became a string.

### JSON-B13 · json.dump

Write one JSON file per provider (`provider_<id>.json`) and list the files created.

### JSON-B14 · JSON from API

Simulate an API response body (a JSON string) for `GET /patients/104` and parse it; print the name and `email or "n/a"`.

### JSON-B15 · Round trip

Check that `json.loads(json.dumps(CLAIMS)) == CLAIMS` (a round trip keeps simple data intact).

## Intermediate

### JSON-I01 · Custom encoder

`json.dumps` fails on `date` and `Decimal`. Show the TypeError, then write a `default=` function that converts dates to ISO strings and
Decimals to strings.

### JSON-I02 · JSONEncoder subclass

Write `class AmeriMedEncoder(json.JSONEncoder)` handling `date`, `set` (sorted list) and dataclasses (`asdict`). Encode a mixed object.

### JSON-I03 · object_hook

Use `object_hook` in `json.loads` to convert any `"date"` / `"dob"` string fields into `date` objects automatically.

### JSON-I04 · Precise numbers

Parse money values exactly with `parse_float=Decimal` and sum `[0.1, 0.2]` from JSON correctly.

### JSON-I05 · Transforming JSON

Load CLAIMS from JSON, group them by payer into `{payer: [claim_ids]}`, and dump the result with sorted keys.

### JSON-I06 · Nested documents

Build a nested JSON document for patient 101: patient fields + `encounters` (each with its claim, or null) + `prescriptions`. Dump with
indent 2 and print the first 12 lines.

### JSON-I07 · JSON Lines

Write ENCOUNTERS as JSON Lines (one JSON object per line) to `encounters.jsonl`, then read it back line by line and count Open
encounters.

### JSON-I08 · API response handling

Parse a fake paginated API response `{"data": [...], "page": 1, "next": "/claims?page=2"}`, follow `next` through 3 pages stored in a
dict (simulating HTTP), and collect all claim ids.

### JSON-I09 · Error responses

Handle API error bodies: given responses `{"error": {"code": 404, "message": "patient not found"}}` and a valid patient body, write
`parse_patient(body)` that raises `LookupError` with the API message for errors.

### JSON-I10 · Merging JSON files

Write three JSON files with partial patient updates and merge them in filename order into one dict per patient (later files win).

### JSON-I11 · Searching JSON

Write `find_keys(obj, key)` that recursively finds all values for a key anywhere in nested JSON (dicts and lists). Find every `"code"` in
a FHIR-like bundle.

### JSON-I12 · Config files

Load a JSON config with defaults: read `config.json` if it exists and merge it over a defaults dict; write the effective config back with
indent. Handle a missing file.

### JSON-I13 · Flattening JSON

Flatten a nested JSON patient record into dotted keys (`address.city`, `allergies.0`) suitable for a CSV export.

### JSON-I14 · Sorting and filtering JSON

Load ENCOUNTERS from JSON, keep only charges above 1000, sort by charge descending and dump just `id` and `charge` pairs.

### JSON-I15 · NaN and Infinity

Show that `json.dumps(float("nan"))` produces `NaN`, which is NOT valid JSON for strict parsers; use `allow_nan=False` to catch it and
replace NaN with null before dumping.

## Advanced

### JSON-A01 · Streaming large JSON

Process a large JSON Lines file (100,000 claims) in a streaming way to compute totals per status without loading everything, and compare
memory peak (tracemalloc) with loading a single big JSON array.

### JSON-A02 · Typed decoding

Decode JSON into dataclasses recursively: `Patient(name, encounters: list[Encounter])`. Write `from_json(cls, data)` that uses
`dataclasses.fields` and type hints to build nested objects.

### JSON-A03 · JSON diff

Write `json_diff(a, b, path="")` that returns a list of `(path, old, new)` changes between two JSON documents (dicts, lists, scalars),
and use it on two versions of a patient record.

### JSON-A04 · JSON Patch

Implement a subset of RFC 6902 JSON Patch (`add`, `remove`, `replace` with `/`-separated paths, `-` to append to a list) and apply a patch
to a patient document.

### JSON-A05 · Canonical JSON and hashing

Create a canonical JSON form (sorted keys, no spaces, UTF-8) so two logically equal records produce the same SHA-256 hash, useful for
change detection and audit trails.

### JSON-A06 · Safe parsing limits

Protect an API from huge or deeply nested JSON: reject bodies larger than 10 KB and nesting deeper than 20 levels (check depth after
parsing with an iterative walk). Test with a normal body, a huge body and a deeply nested one.

### JSON-A07 · Versioned documents

Migrate stored JSON documents between schema versions: v1 has `"name": "Maria Lopez"`, v2 splits it into `first`/`last`, v3 renames
`dob` to `birth_date`. Write migration functions chained by version and migrate a v1 document to v3.

### JSON-A08 · FHIR-style bundle

Build a FHIR-like `Bundle` JSON containing a `Patient` resource and its `Encounter` resources (with references `"Patient/101"`) from the
amerimed data, then parse it back and resolve each encounter's patient reference.

### JSON-A09 · Performance

Compare `json.dumps` speed with and without `indent` and `sort_keys` for 20,000 records, and compare output sizes. Print the size
ratio and whether compact dumping was faster.

### JSON-A10 · Partial parsing

Use `json.JSONDecoder().raw_decode` to parse several JSON objects concatenated in one string (some systems send them back-to-back without
separators), with optional whitespace between them.

### JSON-A11 · Redaction

Write `redact(obj, fields)` that returns a deep copy of any JSON-like structure with sensitive fields (`ssn`, `email`, `phone`) replaced by
`"***"` at any depth, and log the redacted paths.

### JSON-A12 · API client wrapper

Write a tiny API client class with a pluggable transport (a function `send(method, path, body) -> (status, text)`). It encodes request
bodies as JSON, decodes responses, raises an `ApiError` with the JSON error message on 4xx/5xx. Test with a fake in-memory transport.

### JSON-A13 · Comparing formats

Compare JSON with `pickle` and `csv` for the same CLAIMS data: size on disk, human-readability and type preservation (floats, None,
nested). Print a small comparison.

### JSON-A14 · Converting JSON to tables

Convert a nested JSON array of patients-with-encounters into two flat tables (patients, encounters with a `patient_id` foreign key) ready
for CSV/database loading, then rebuild the nested JSON from the tables and check the round trip.

### JSON-A15 · Event log

Store an append-only audit log as JSON Lines with a sequence number and a hash chain (each entry includes the previous entry's hash).
Write 4 events, then verify the chain and detect tampering after modifying one line.
