# 34 · JSON Schema Validation (jsonschema) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/34_jsonschema.md) · Source: [34_jsonschema.py](34_jsonschema.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
PATIENT_SCHEMA = {
    "type": "object",
    "required": ["patient_id", "name", "dob", "state"],
    "properties": {
        "patient_id": {"type": "integer", "minimum": 1},
        "name": {"type": "string", "minLength": 3},
        "dob": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"},
        "state": {"type": "string", "enum": ["TX", "NY", "IL", "CA", "FL"]},
        "email": {"type": ["string", "null"]},
    },
}


def _schema_text():
    import json
    return "PATIENT_SCHEMA = " + json.dumps(PATIENT_SCHEMA, indent=4)
```

## Beginner

### JSCH-B01 · validate

Write a schema requiring an object with an integer `patient_id` and a string `name`. Validate `PATIENTS[0]` with `jsonschema.validate`
(no exception means valid).

```python
import jsonschema
from amerimed import PATIENTS
schema = {"type": "object", "required": ["patient_id", "name"],
          "properties": {"patient_id": {"type": "integer"}, "name": {"type": "string"}}}
jsonschema.validate(PATIENTS[0], schema)
print("valid")
```

Output:

```text
valid
```

### JSCH-B02 · ValidationError

Validate `{"patient_id": "101", "name": "Maria"}` against the same schema and catch `jsonschema.ValidationError`; print `e.message`.

```python
import jsonschema
schema = {"type": "object", "required": ["patient_id", "name"],
          "properties": {"patient_id": {"type": "integer"}, "name": {"type": "string"}}}
try:
    jsonschema.validate({"patient_id": "101", "name": "Maria"}, schema)
except jsonschema.ValidationError as e:
    print(e.message)
```

Output:

```text
'101' is not of type 'integer'
```

### JSCH-B03 · required

Show the error for a missing required field: validate `{"name": "Maria"}`.

```python
import jsonschema
schema = {"type": "object", "required": ["patient_id", "name"]}
try:
    jsonschema.validate({"name": "Maria"}, schema)
except jsonschema.ValidationError as e:
    print(e.message)
```

Output:

```text
'patient_id' is a required property
```

### JSCH-B04 · enum

Use `enum` to allow only claim statuses Paid, Denied, Pending. Validate all CLAIMS and one claim with status `"Lost"`.

```python
import jsonschema
from amerimed import CLAIMS
schema = {"type": "object", "properties": {"status": {"enum": ["Paid", "Denied", "Pending"]}}}
for c in CLAIMS + [{**CLAIMS[0], "status": "Lost"}]:
    try:
        jsonschema.validate(c, schema)
    except jsonschema.ValidationError as e:
        print(c["claim_id"], e.message)
print("checked", len(CLAIMS) + 1)
```

Output:

```text
C-5001 'Lost' is not one of ['Paid', 'Denied', 'Pending']
checked 9
```

### JSCH-B05 · Numeric ranges

Use `minimum`/`maximum` for systolic (70-250) and `exclusiveMinimum: 0` for billed. Validate a vitals object with systolic 300.

```python
import jsonschema
schema = {"type": "object", "properties": {"systolic": {"type": "integer", "minimum": 70, "maximum": 250},
                                           "billed": {"type": "number", "exclusiveMinimum": 0}}}
try:
    jsonschema.validate({"systolic": 300, "billed": 10}, schema)
except jsonschema.ValidationError as e:
    print(e.message)
```

Output:

```text
300 is greater than the maximum of 250
```

### JSCH-B06 · String constraints

Use `pattern` for claim ids (`^C-\d{4}$`) and `minLength`/`maxLength` for state codes (exactly 2). Validate a bad claim id `"X-1"`.

```python
import jsonschema
schema = {"type": "object", "properties": {"claim_id": {"type": "string", "pattern": r"^C-\d{4}$"},
                                           "state": {"type": "string", "minLength": 2, "maxLength": 2}}}
try:
    jsonschema.validate({"claim_id": "X-1", "state": "TX"}, schema)
except jsonschema.ValidationError as e:
    print(e.message)
```

Output:

```text
'X-1' does not match '^C-\\d{4}$'
```

### JSCH-B07 · Nullable fields

Allow `email` to be a string or null with `"type": ["string", "null"]`. Validate every patient in PATIENTS against PATIENT_SCHEMA style
rules (copy the schema into your answer).

```python
import jsonschema
from amerimed import PATIENTS
schema = {"type": "object", "properties": {"email": {"type": ["string", "null"]}}}
for p in PATIENTS:
    jsonschema.validate(p, schema)
print("all", len(PATIENTS), "patients valid")
```

Output:

```text
all 8 patients valid
```

### JSCH-B08 · Arrays

Write a schema for an array of drug names (strings, at least 1 item, unique). Validate `["Metformin", "Lisinopril"]` and
`["Metformin", "Metformin"]`.

```python
import jsonschema
schema = {"type": "array", "items": {"type": "string"}, "minItems": 1, "uniqueItems": True}
for data in (["Metformin", "Lisinopril"], ["Metformin", "Metformin"]):
    try:
        jsonschema.validate(data, schema)
        print(data, "valid")
    except jsonschema.ValidationError as e:
        print(data, e.message)
```

Output:

```text
['Metformin', 'Lisinopril'] valid
['Metformin', 'Metformin'] ['Metformin', 'Metformin'] has non-unique elements
```

### JSCH-B09 · Nested objects

Validate a nested patient with an `address` object that requires `city` and a 5-digit `zip`. Use a bad zip `"787"`.

```python
import jsonschema
schema = {"type": "object", "properties": {"address": {"type": "object", "required": ["city", "zip"],
                                                       "properties": {"zip": {"type": "string", "pattern": r"^\d{5}$"}}}}}
try:
    jsonschema.validate({"address": {"city": "Austin", "zip": "787"}}, schema)
except jsonschema.ValidationError as e:
    print(list(e.path), e.message)
```

Output:

```text
['address', 'zip'] '787' does not match '^\\d{5}$'
```

### JSCH-B10 · additionalProperties

Use `"additionalProperties": false` so unknown fields are rejected. Validate a vitals object with a typo field `"sytolic"`.

```python
import jsonschema
schema = {"type": "object", "properties": {"systolic": {"type": "integer"}, "diastolic": {"type": "integer"}},
          "additionalProperties": False}
try:
    jsonschema.validate({"sytolic": 128, "diastolic": 82}, schema)
except jsonschema.ValidationError as e:
    print(e.message)
```

Output:

```text
Additional properties are not allowed ('sytolic' was unexpected)
```

### JSCH-B11 · Validator class

Create a `Draft202012Validator(schema)` and use `is_valid()` to check several claims without exceptions.

```python
from jsonschema import Draft202012Validator
from amerimed import CLAIMS
v = Draft202012Validator({"type": "object", "properties": {"paid": {"type": "number", "minimum": 0}}})
print([v.is_valid(c) for c in CLAIMS[:3]], v.is_valid({"paid": -1}))
```

Output:

```text
[True, True, True] False
```

### JSCH-B12 · Schema check

Check that a schema itself is valid with `Draft202012Validator.check_schema`, and catch `SchemaError` for `{"type": "integr"}`.

```python
from jsonschema import Draft202012Validator, SchemaError
Draft202012Validator.check_schema({"type": "integer"})
try:
    Draft202012Validator.check_schema({"type": "integr"})
except SchemaError as e:
    print("SchemaError:", e.message[:60])
```

Output:

```text
SchemaError: 'integr' is not valid under any of the given schemas
```

### JSCH-B13 · Validating JSON text

Load a JSON string with `json.loads`, then validate it with jsonschema. Show both steps' errors: invalid JSON vs invalid data.

```python
import json
import jsonschema
schema = {"type": "object", "required": ["patient_id"]}
for text in ('{"patient_id": 101}', '{"patient_id": 101', '{"name": "x"}'):
    try:
        jsonschema.validate(json.loads(text), schema)
        print("valid")
    except json.JSONDecodeError:
        print("not JSON")
    except jsonschema.ValidationError as e:
        print("invalid:", e.message)
```

Output:

```text
valid
not JSON
invalid: 'patient_id' is a required property
```

### JSCH-B14 · const and default

Use `const` to require `"resourceType": "Patient"` and show that `default` is only documentation (jsonschema does not fill defaults).

```python
import jsonschema
schema = {"type": "object", "properties": {"resourceType": {"const": "Patient"},
                                           "active": {"type": "boolean", "default": True}}}
doc = {"resourceType": "Patient"}
jsonschema.validate(doc, schema)
print("active" in doc)
try:
    jsonschema.validate({"resourceType": "Encounter"}, schema)
except jsonschema.ValidationError as e:
    print(e.message)
```

Output:

```text
False
'Patient' was expected
```

### JSCH-B15 · Validate a list

Validate every encounter in ENCOUNTERS against a schema where `charge` is a number or null and `type` is an enum. Count valid rows.

```python
from jsonschema import Draft202012Validator
from amerimed import ENCOUNTERS
v = Draft202012Validator({"type": "object", "properties": {"charge": {"type": ["number", "null"]},
                                                           "type": {"enum": ["Outpatient", "Inpatient", "Emergency"]}}})
print(sum(v.is_valid(e) for e in ENCOUNTERS), len(ENCOUNTERS))
```

Output:

```text
10 10
```

## Intermediate

### JSCH-I01 · iter_errors

Collect ALL errors for an invalid patient (not just the first) with `iter_errors`, printing the JSON path and message of each.

```python
from jsonschema import Draft202012Validator
schema = {
    "type": "object", "required": ["patient_id", "name", "dob", "state"],
    "properties": {"patient_id": {"type": "integer", "minimum": 1}, "name": {"type": "string", "minLength": 3},
                   "dob": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"},
                   "state": {"enum": ["TX", "NY", "IL", "CA", "FL"]}}}
bad = {"patient_id": 0, "name": "Al", "dob": "03/12/1984"}
for err in sorted(Draft202012Validator(schema).iter_errors(bad), key=lambda e: list(e.path)):
    print(err.json_path, "-", err.message)
```

Output:

```text
$ - 'state' is a required property
$.dob - '03/12/1984' does not match '^\\d{4}-\\d{2}-\\d{2}$'
$.name - 'Al' is too short
$.patient_id - 0 is less than the minimum of 1
```

### JSCH-I02 · $defs and $ref

Define reusable `$defs` for `money` (number >= 0, multipleOf 0.01) and `claimId`, and reference them with `$ref` in a claim schema.
Validate CLAIMS.

```python
from jsonschema import Draft202012Validator
from amerimed import CLAIMS
schema = {"$defs": {"money": {"type": "number", "minimum": 0, "multipleOf": 0.01},
                    "claimId": {"type": "string", "pattern": r"^C-\d{4}$"}},
          "type": "object", "required": ["claim_id", "billed", "paid"],
          "properties": {"claim_id": {"$ref": "#/$defs/claimId"}, "billed": {"$ref": "#/$defs/money"},
                         "paid": {"$ref": "#/$defs/money"}}}
v = Draft202012Validator(schema)
print(all(v.is_valid(c) for c in CLAIMS), v.is_valid({"claim_id": "C-1", "billed": 10.005, "paid": 0}))
```

Output:

```text
True False
```

### JSCH-I03 · Arrays of objects

Validate a whole patient document with an `encounters` array whose items must have `encounter_id` (int) and `type` (enum). Show the
path of an error inside the array.

```python
from jsonschema import Draft202012Validator
schema = {"type": "object", "properties": {"encounters": {"type": "array", "items": {
    "type": "object", "required": ["encounter_id", "type"],
    "properties": {"encounter_id": {"type": "integer"}, "type": {"enum": ["Outpatient", "Inpatient", "Emergency"]}}}}}}
doc = {"encounters": [{"encounter_id": 1001, "type": "Outpatient"}, {"encounter_id": "1002", "type": "Telehealth"}]}
for e in Draft202012Validator(schema).iter_errors(doc):
    print(list(e.absolute_path), e.message)
```

Output:

```text
['encounters', 1, 'encounter_id'] '1002' is not of type 'integer'
['encounters', 1, 'type'] 'Telehealth' is not one of ['Outpatient', 'Inpatient', 'Emergency']
```

### JSCH-I04 · Conditional schemas

Use `if`/`then` so that when `status` is `"Denied"`, a `denial_reason` string is required. Validate a denied claim with and without
the reason.

```python
from jsonschema import Draft202012Validator
schema = {"type": "object",
          "if": {"properties": {"status": {"const": "Denied"}}},
          "then": {"required": ["denial_reason"], "properties": {"denial_reason": {"type": "string", "minLength": 3}}}}
v = Draft202012Validator(schema)
print(v.is_valid({"status": "Denied", "denial_reason": "not covered"}), v.is_valid({"status": "Denied"}),
      v.is_valid({"status": "Paid"}))
```

Output:

```text
True False True
```

### JSCH-I05 · Formats

Use `format: "date"` and `format: "email"` with `FormatChecker()` (formats are NOT checked unless you pass a format checker). Validate
good and bad values.

```python
from jsonschema import Draft202012Validator, FormatChecker
schema = {"type": "object", "properties": {"dob": {"type": "string", "format": "date"},
                                           "email": {"type": "string", "format": "email"}}}
without = Draft202012Validator(schema)
with_fmt = Draft202012Validator(schema, format_checker=FormatChecker())
bad = {"dob": "1984-02-30", "email": "not-an-email"}
print(without.is_valid(bad), sorted(e.message for e in with_fmt.iter_errors(bad)))
```

Output:

```text
True ["'1984-02-30' is not a 'date'", "'not-an-email' is not a 'email'"]
```

### JSCH-I06 · oneOf / anyOf

Model a payment that is either a card payment (`method: card`, `last4`) or an insurance payment (`method: insurance`, `payer`) with
`oneOf`. Validate examples including one that matches neither.

```python
from jsonschema import Draft202012Validator
schema = {"oneOf": [
    {"type": "object", "required": ["method", "last4"],
     "properties": {"method": {"const": "card"}, "last4": {"type": "string", "pattern": r"^\d{4}$"}}},
    {"type": "object", "required": ["method", "payer"],
     "properties": {"method": {"const": "insurance"}, "payer": {"type": "string"}}}]}
v = Draft202012Validator(schema)
for p in ({"method": "card", "last4": "4242"}, {"method": "insurance", "payer": "Aetna"}, {"method": "cash"}):
    print(p, v.is_valid(p))
```

Output:

```text
{'method': 'card', 'last4': '4242'} True
{'method': 'insurance', 'payer': 'Aetna'} True
{'method': 'cash'} False
```

### JSCH-I07 · Error reporting

Turn jsonschema errors into a friendly list of `{"field": "address.zip", "problem": "..."}` dicts for an API response.

```python
import json
from jsonschema import Draft202012Validator
schema = {"type": "object", "required": ["name"],
          "properties": {"name": {"type": "string"}, "address": {"type": "object", "properties": {
              "zip": {"type": "string", "pattern": r"^\d{5}$"}}}}}
bad = {"address": {"zip": "78"}}
errors = [{"field": ".".join(map(str, e.absolute_path)) or "(root)", "problem": e.message}
          for e in Draft202012Validator(schema).iter_errors(bad)]
print(json.dumps({"errors": errors}, indent=1))
```

Output:

```text
{
 "errors": [
  {
   "field": "(root)",
   "problem": "'name' is a required property"
  },
  {
   "field": "address.zip",
   "problem": "'78' does not match '^\\\\d{5}$'"
  }
 ]
}
```

### JSCH-I08 · Schema from file

Store PATIENT_SCHEMA (copy it into the answer) in `patient.schema.json`, load it, and validate a batch of patients from a JSON file.

```python
import json
from jsonschema import Draft202012Validator
from amerimed import PATIENTS
schema = {"type": "object", "required": ["patient_id", "name", "dob", "state"],
          "properties": {"patient_id": {"type": "integer"}, "state": {"enum": ["TX", "NY", "IL", "CA", "FL"]}}}
json.dump(schema, open("patient.schema.json", "w"), indent=2)
json.dump(PATIENTS + [{"patient_id": 999, "name": "Bad", "dob": "2000-01-01", "state": "ZZ"}], open("batch.json", "w"))
v = Draft202012Validator(json.load(open("patient.schema.json")))
print([p["patient_id"] for p in json.load(open("batch.json")) if not v.is_valid(p)])
```

Output:

```text
[999]
```

### JSCH-I09 · Dependent fields

Use `dependentRequired` so that if `insurance_id` is present then `insurance` must be too, and `dependentSchemas` so that when `discharge_date`
exists the `status` must be `"Closed"`.

```python
from jsonschema import Draft202012Validator
schema = {"type": "object", "dependentRequired": {"insurance_id": ["insurance"]},
          "dependentSchemas": {"discharge_date": {"properties": {"status": {"const": "Closed"}}, "required": ["status"]}}}
v = Draft202012Validator(schema)
print(v.is_valid({"insurance_id": "A1"}), v.is_valid({"insurance_id": "A1", "insurance": "Aetna"}),
      v.is_valid({"discharge_date": "2024-01-10", "status": "Open"}))
```

Output:

```text
False True False
```

### JSCH-I10 · patternProperties

Validate a lab results object where keys are test codes matching `^[A-Z0-9]{2,6}$` and values are numbers, using `patternProperties`
and `additionalProperties: false`.

```python
from jsonschema import Draft202012Validator
schema = {"type": "object", "patternProperties": {"^[A-Z0-9]{2,6}$": {"type": "number"}}, "additionalProperties": False}
v = Draft202012Validator(schema)
print(v.is_valid({"GLU": 105, "A1C": 6.1}), v.is_valid({"glucose": 105}), v.is_valid({"GLU": "high"}))
```

Output:

```text
True False False
```

### JSCH-I11 · Best match

When several branches of `anyOf` fail, use `jsonschema.exceptions.best_match` to report the most relevant error.

```python
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match
schema = {"anyOf": [{"type": "object", "required": ["patient_id"]}, {"type": "object", "required": ["mrn"]}],
          "properties": {"patient_id": {"type": "integer"}}}
err = best_match(Draft202012Validator(schema).iter_errors({"patient_id": "abc"}))
print(err.message)
```

Output:

```text
'abc' is not of type 'integer'
```

### JSCH-I12 · Validating API payloads

Write `create_encounter(payload)` that validates a JSON payload against an encounter schema and returns `(201, record)` or `(422,
errors)`. Test with a good and a bad payload.

```python
from jsonschema import Draft202012Validator
schema = {"type": "object", "required": ["patient_id", "provider_id", "date", "type"], "additionalProperties": False,
          "properties": {"patient_id": {"type": "integer"}, "provider_id": {"type": "integer"},
                         "date": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"},
                         "type": {"enum": ["Outpatient", "Inpatient", "Emergency"]}}}
validator = Draft202012Validator(schema)

def create_encounter(payload):
    errors = [e.message for e in validator.iter_errors(payload)]
    return (422, errors) if errors else (201, {"encounter_id": 1011, **payload})

print(create_encounter({"patient_id": 101, "provider_id": 2, "date": "2024-04-01", "type": "Outpatient"}))
print(create_encounter({"patient_id": 101, "date": "April 1", "type": "Visit", "notes": "x"}))
```

Output:

```text
(201, {'encounter_id': 1011, 'patient_id': 101, 'provider_id': 2, 'date': '2024-04-01', 'type': 'Outpatient'})
(422, ["'provider_id' is a required property", "Additional properties are not allowed ('notes' was unexpected)", "'April 1' does not match '^\\\\d{4}-\\\\d{2}-\\\\d{2}$'", "'Visit' is not one of ['Outpatient', 'Inpatient', 'Emergency']"])
```

### JSCH-I13 · Array constraints

Use `contains` with `minContains` to require that a care team array includes at least one item with `role: "physician"`, and `maxItems` 5.

```python
from jsonschema import Draft202012Validator
schema = {"type": "array", "maxItems": 5, "contains": {"properties": {"role": {"const": "physician"}}, "required": ["role"]},
          "minContains": 1}
v = Draft202012Validator(schema)
print(v.is_valid([{"role": "nurse"}, {"role": "physician"}]), v.is_valid([{"role": "nurse"}]))
```

Output:

```text
True False
```

### JSCH-I14 · Draft versions

Use `jsonschema.validators.validator_for(schema)` to pick the right validator class from a schema's `$schema` URI (Draft 7 vs 2020-12)
and print the class names.

```python
from jsonschema.validators import validator_for
for uri in ("http://json-schema.org/draft-07/schema#", "https://json-schema.org/draft/2020-12/schema"):
    print(validator_for({"$schema": uri}).__name__)
```

Output:

```text
Draft7Validator
Draft202012Validator
```

### JSCH-I15 · Validating CSV rows

Convert CSV rows (strings) to typed dicts and validate them with a schema, reporting row numbers with errors. Use CLAIMS written to CSV
plus one bad row.

```python
import csv
from jsonschema import Draft202012Validator
from amerimed import CLAIMS
with open("claims.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
    w.writeheader()
    w.writerows(CLAIMS + [{**CLAIMS[0], "claim_id": "BAD", "billed": "-3"}])
v = Draft202012Validator({"type": "object", "properties": {"claim_id": {"pattern": r"^C-\d{4}$"},
                                                           "billed": {"type": "number", "minimum": 0}}})
with open("claims.csv", newline="") as f:
    for n, row in enumerate(csv.DictReader(f), 2):
        row = {**row, "billed": float(row["billed"]), "paid": float(row["paid"])}
        for e in v.iter_errors(row):
            print(n, e.json_path, e.message)
```

Output:

```text
10 $.claim_id 'BAD' does not match '^C-\\d{4}$'
10 $.billed -3.0 is less than the minimum of 0
```

## Advanced

### JSCH-A01 · Custom format checker

Register custom formats on a `FormatChecker`: `"icd10"` (must exist in ICD10_CODES) and `"npi"` (10 digits passing the Luhn check with
prefix 80840). Validate a diagnosis payload.

```python
from jsonschema import Draft202012Validator, FormatChecker
from amerimed import ICD10_CODES
checker = FormatChecker()

@checker.checks("icd10")
def is_icd10(value):
    return value in ICD10_CODES

@checker.checks("npi")
def is_npi(value):
    digits = "80840" + value
    if not (len(value) == 10 and value.isdigit()):
        return False
    total = 0
    for i, d in enumerate(reversed(digits)):
        n = int(d) * (2 if i % 2 else 1)
        total += n - 9 if n > 9 else n
    return total % 10 == 0

schema = {"type": "object", "properties": {"code": {"type": "string", "format": "icd10"},
                                           "npi": {"type": "string", "format": "npi"}}}
v = Draft202012Validator(schema, format_checker=checker)
print(v.is_valid({"code": "I10", "npi": "1234567893"}), [e.message for e in v.iter_errors({"code": "Z99", "npi": "1234567890"})])
```

Output:

```text
True ["'Z99' is not a 'icd10'", "'1234567890' is not a 'npi'"]
```

### JSCH-A02 · Custom keyword

Extend a validator with a custom keyword `"maxDecimals": 2` using `jsonschema.validators.extend`, so money values with more than 2
decimals fail.

```python
from decimal import Decimal
from jsonschema import Draft202012Validator, ValidationError
from jsonschema.validators import extend

def max_decimals(validator, limit, instance, schema):
    if isinstance(instance, (int, float)) and -Decimal(str(instance)).as_tuple().exponent > limit:
        yield ValidationError(f"{instance} has more than {limit} decimals")

MoneyValidator = extend(Draft202012Validator, {"maxDecimals": max_decimals})
v = MoneyValidator({"type": "object", "properties": {"paid": {"type": "number", "maxDecimals": 2}}})
print(v.is_valid({"paid": 144.0}), [e.message for e in v.iter_errors({"paid": 144.001})])
```

Output:

```text
True ['144.001 has more than 2 decimals']
```

### JSCH-A03 · Cross-field rules

JSON Schema can't easily compare two fields (paid <= billed). Combine schema validation with a Python rule layer: validate structure first,
then run business rules only if the structure is valid. Return combined errors for several claims.

```python
from jsonschema import Draft202012Validator
from amerimed import CLAIMS
structure = Draft202012Validator({"type": "object", "required": ["claim_id", "billed", "paid"],
                                  "properties": {"billed": {"type": "number"}, "paid": {"type": "number"}}})
rules = [(lambda c: c["paid"] <= c["billed"], "paid exceeds billed"),
         (lambda c: c.get("status") != "Paid" or c["paid"] > 0, "Paid claim with zero payment")]

def validate(c):
    errors = [e.message for e in structure.iter_errors(c)]
    if not errors:
        errors = [msg for rule, msg in rules if not rule(c)]
    return errors

for c in CLAIMS[:2] + [{**CLAIMS[0], "paid": 999}, {**CLAIMS[1], "paid": 0}, {"claim_id": "X", "billed": "ten"}]:
    print(c.get("claim_id"), validate(c))
```

Output:

```text
C-5001 []
C-5002 []
C-5001 ['paid exceeds billed']
C-5002 ['Paid claim with zero payment']
X ["'paid' is a required property", "'ten' is not of type 'number'"]
```

### JSCH-A04 · Schema registry with $id

Build a small schema registry with `referencing.Registry` where `patient.json` references `address.json` by `$id`. Validate a patient with
a nested address.

```python
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
address = {"$schema": "https://json-schema.org/draft/2020-12/schema",
           "$id": "https://amerimed.example/address.json", "type": "object", "required": ["zip"],
           "properties": {"zip": {"type": "string", "pattern": r"^\d{5}$"}}}
patient = {"$id": "https://amerimed.example/patient.json", "type": "object",
           "properties": {"address": {"$ref": "address.json"}}}
registry = Registry().with_resource(address["$id"], Resource.from_contents(address))
v = Draft202012Validator(patient, registry=registry)
print(v.is_valid({"address": {"zip": "78701"}}), v.is_valid({"address": {"zip": "7"}}))
```

Output:

```text
True False
```

### JSCH-A05 · Generating schemas

Generate a JSON Schema automatically from sample records (infer types, nullability from None values, required = keys present in all
samples). Generate one for PATIENTS and validate all patients against it.

```python
import json
from jsonschema import Draft202012Validator
from amerimed import PATIENTS
type_name = {str: "string", int: "integer", float: "number", bool: "boolean", type(None): "null"}

def infer(samples):
    props, keys = {}, set(samples[0])
    for s in samples:
        keys &= set(s)
        for k, v in s.items():
            props.setdefault(k, set()).add(type_name[type(v)])
    return {"type": "object", "required": sorted(keys),
            "properties": {k: {"type": sorted(t) if len(t) > 1 else t.pop()} for k, t in props.items()}}

schema = infer(PATIENTS)
print(json.dumps(schema["properties"]["email"]), schema["required"][:3])
print(all(Draft202012Validator(schema).is_valid(p) for p in PATIENTS))
```

Output:

```text
{"type": ["null", "string"]} ['dob', 'email', 'gender']
True
```

### JSCH-A06 · Performance

Validate 20,000 records with a compiled validator object vs calling `jsonschema.validate` each time (which re-checks the schema). Print
whether reusing the validator was faster.

```python
import timeit
import jsonschema
from jsonschema import Draft202012Validator
from amerimed import CLAIMS
schema = {"type": "object", "properties": {"billed": {"type": "number", "minimum": 0}, "status": {"enum": ["Paid", "Denied", "Pending"]}}}
rows = [CLAIMS[i % len(CLAIMS)] for i in range(20_000)]
v = Draft202012Validator(schema)
t_reuse = timeit.timeit(lambda: [v.is_valid(r) for r in rows], number=1)
t_each = timeit.timeit(lambda: [jsonschema.validate(r, schema) for r in rows[:2000]], number=1) * 10
print("reusing validator faster:", t_reuse < t_each)
```

Output:

```text
reusing validator faster: True
```

### JSCH-A07 · Versioned schemas

Support multiple API versions: payloads carry `"schema_version"`; pick the matching schema from a dict (v1 requires `name`, v2 requires
`first`/`last`), validate, and reject unknown versions.

```python
from jsonschema import Draft202012Validator
schemas = {1: {"type": "object", "required": ["name"]}, 2: {"type": "object", "required": ["first", "last"]}}

def validate(payload):
    version = payload.get("schema_version")
    if version not in schemas:
        return [f"unsupported schema_version {version!r}"]
    return [e.message for e in Draft202012Validator(schemas[version]).iter_errors(payload)]

for p in ({"schema_version": 1, "name": "Maria"}, {"schema_version": 2, "first": "Maria"}, {"schema_version": 9}):
    print(p, validate(p))
```

Output:

```text
{'schema_version': 1, 'name': 'Maria'} []
{'schema_version': 2, 'first': 'Maria'} ["'last' is a required property"]
{'schema_version': 9} ['unsupported schema_version 9']
```

### JSCH-A08 · Schema for FHIR-like resource

Write a schema for a simplified FHIR `Patient` (resourceType const, `id` string, `name` array of `{family, given[]}` with minItems 1,
`gender` enum, `birthDate` date format, optional `telecom` array of `{system: phone|email, value}`). Validate a good and a bad resource.

```python
from jsonschema import Draft202012Validator, FormatChecker
schema = {"type": "object", "required": ["resourceType", "id", "name"],
          "properties": {"resourceType": {"const": "Patient"}, "id": {"type": "string"},
                         "name": {"type": "array", "minItems": 1, "items": {
                             "type": "object", "required": ["family"],
                             "properties": {"family": {"type": "string"}, "given": {"type": "array", "items": {"type": "string"}}}}},
                         "gender": {"enum": ["male", "female", "other", "unknown"]},
                         "birthDate": {"type": "string", "format": "date"},
                         "telecom": {"type": "array", "items": {"type": "object", "required": ["system", "value"],
                                                                "properties": {"system": {"enum": ["phone", "email"]}}}}}}
v = Draft202012Validator(schema, format_checker=FormatChecker())
good = {"resourceType": "Patient", "id": "101", "name": [{"family": "Lopez", "given": ["Maria"]}], "gender": "female",
        "birthDate": "1984-03-12", "telecom": [{"system": "phone", "value": "512-555-0101"}]}
bad = {"resourceType": "Patient", "id": 101, "name": [], "gender": "F", "birthDate": "1984-13-01", "telecom": [{"system": "fax"}]}
print(v.is_valid(good), sorted(e.json_path for e in v.iter_errors(bad)))
```

Output:

```text
True ['$.birthDate', '$.gender', '$.id', '$.name', '$.telecom[0]', '$.telecom[0].system']
```

### JSCH-A09 · Data contracts in pipelines

Use JSON Schema as a data contract between pipeline stages: stage 1 produces records, a decorator `@produces(schema)` validates every
output record and raises with the record index on violation. Show a stage that breaks the contract.

```python
import functools
from jsonschema import Draft202012Validator
from amerimed import ENCOUNTERS

def produces(schema):
    v = Draft202012Validator(schema)

    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*a, **k):
            out = fn(*a, **k)
            for i, rec in enumerate(out):
                errs = list(v.iter_errors(rec))
                if errs:
                    raise ValueError(f"{fn.__name__} broke contract at record {i}: {errs[0].message}")
            return out
        return wrapper
    return deco

contract = {"type": "object", "required": ["encounter_id", "charge"], "properties": {"charge": {"type": "number"}}}

@produces(contract)
def billable(encounters):
    return [{"encounter_id": e["encounter_id"], "charge": e["charge"]} for e in encounters]

try:
    billable(ENCOUNTERS)
except ValueError as e:
    print(e)
print(len(billable([e for e in ENCOUNTERS if e["charge"] is not None])))
```

Output:

```text
billable broke contract at record 9: None is not of type 'number'
9
```

### JSCH-A10 · Testing schemas

Write a table of test cases `(document, should_be_valid)` for PATIENT_SCHEMA (copy it) and run them, reporting any case where the schema
behaves unexpectedly — a "unit test" for the schema itself.

```python
from jsonschema import Draft202012Validator
schema = {"type": "object", "required": ["patient_id", "name", "dob", "state"],
          "properties": {"patient_id": {"type": "integer", "minimum": 1}, "name": {"type": "string", "minLength": 3},
                         "dob": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"},
                         "state": {"enum": ["TX", "NY", "IL", "CA", "FL"]}}}
base = {"patient_id": 1, "name": "Ann Lee", "dob": "2000-01-01", "state": "TX"}
cases = [(base, True), ({**base, "patient_id": 0}, False), ({**base, "name": "Al"}, False),
         ({**base, "dob": "2000-1-1"}, False), ({**base, "state": "tx"}, False), ({**base, "extra": 1}, True),
         ({**base, "patient_id": True}, False)]
v = Draft202012Validator(schema)
failures = [(doc, expected) for doc, expected in cases if v.is_valid(doc) != expected]
print(f"{len(cases) - len(failures)}/{len(cases)} cases behave as expected", failures)
```

Output:

```text
7/7 cases behave as expected []
```

### JSCH-A11 · Partial updates

Validate PATCH payloads: all fields optional but each must still follow its rules, and at least one field must be present
(`minProperties: 1`). Derive the PATCH schema from PATIENT_SCHEMA automatically by removing `required`.

```python
import copy
from jsonschema import Draft202012Validator
full = {"type": "object", "required": ["patient_id", "name", "state"], "additionalProperties": False,
        "properties": {"patient_id": {"type": "integer"}, "name": {"type": "string", "minLength": 3},
                       "state": {"enum": ["TX", "NY", "IL", "CA", "FL"]}, "email": {"type": ["string", "null"]}}}
patch = copy.deepcopy(full)
patch.pop("required")
patch["minProperties"] = 1
patch["properties"].pop("patient_id")
v = Draft202012Validator(patch)
for p in ({"email": "a@b.com"}, {}, {"state": "ZZ"}, {"patient_id": 5}):
    print(p, [e.message for e in v.iter_errors(p)])
```

Output:

```text
{'email': 'a@b.com'} []
{} ['{} should be non-empty']
{'state': 'ZZ'} ["'ZZ' is not one of ['TX', 'NY', 'IL', 'CA', 'FL']"]
{'patient_id': 5} ["Additional properties are not allowed ('patient_id' was unexpected)"]
```

### JSCH-A12 · Localised messages

Map jsonschema error `validator` keywords (`required`, `enum`, `pattern`, `minimum`, `type`) to friendly Spanish/English messages for a
patient portal, using `error.validator` and `error.validator_value`.

```python
from jsonschema import Draft202012Validator
messages = {
    "en": {"required": "Please fill in {field}", "enum": "{field} must be one of {allowed}", "type": "{field} has the wrong type",
           "pattern": "{field} has the wrong format", "minimum": "{field} must be at least {allowed}"},
    "es": {"required": "Por favor complete {field}", "enum": "{field} debe ser uno de {allowed}", "type": "{field} tiene tipo incorrecto",
           "pattern": "{field} tiene formato incorrecto", "minimum": "{field} debe ser al menos {allowed}"},
}
schema = {"type": "object", "required": ["name"], "properties": {"state": {"enum": ["TX", "NY"]},
                                                                 "age": {"type": "integer", "minimum": 0}}}
errs = list(Draft202012Validator(schema).iter_errors({"state": "ZZ", "age": -1}))
for lang in ("en", "es"):
    out = []
    for e in errs:
        field = e.path[-1] if e.path else e.validator_value[0]
        out.append(messages[lang][e.validator].format(field=field, allowed=e.validator_value))
    print(lang, sorted(out))
```

Output:

```text
en ['Please fill in name', 'age must be at least 0', "state must be one of ['TX', 'NY']"]
es ['Por favor complete name', 'age debe ser al menos 0', "state debe ser uno de ['TX', 'NY']"]
```

### JSCH-A13 · Bulk validation report

Validate a large batch (5,000 generated encounter payloads with ~3% errors) and produce a report: error counts per JSON path + keyword
and the first example row for each.

```python
import random
from collections import Counter
from jsonschema import Draft202012Validator
random.seed(8)
schema = {"type": "object", "required": ["patient_id", "type", "charge"],
          "properties": {"patient_id": {"type": "integer"}, "type": {"enum": ["Outpatient", "Inpatient", "Emergency"]},
                         "charge": {"type": "number", "minimum": 0}}}
rows = []
for i in range(5000):
    r = {"patient_id": 100 + i % 8, "type": random.choice(["Outpatient", "Inpatient", "Emergency"]), "charge": random.uniform(10, 9000)}
    roll = random.random()
    if roll < 0.01:
        r["type"] = "Telehealth"
    elif roll < 0.02:
        r["charge"] = -1
    elif roll < 0.03:
        del r["patient_id"]
    rows.append(r)
v = Draft202012Validator(schema)
counts, first = Counter(), {}
for i, r in enumerate(rows):
    for e in v.iter_errors(r):
        key = (e.json_path, e.validator)
        counts[key] += 1
        first.setdefault(key, i)
for key, n in counts.most_common():
    print(key, n, "first at row", first[key])
```

Output:

```text
('$.charge', 'minimum') 58 first at row 37
('$', 'required') 54 first at row 132
('$.type', 'enum') 36 first at row 309
```

### JSCH-A14 · Default filling

jsonschema does not insert `default` values. Extend the validator so that validating a document also fills in missing properties that have
a `default` (the documented "extending validators" recipe), then validate an encounter payload missing `status` and `priority`.

```python
from jsonschema import Draft202012Validator, validators

def extend_with_default(validator_class):
    validate_properties = validator_class.VALIDATORS["properties"]

    def set_defaults(validator, properties, instance, schema):
        for prop, sub in properties.items():
            if isinstance(instance, dict) and "default" in sub:
                instance.setdefault(prop, sub["default"])
        yield from validate_properties(validator, properties, instance, schema)

    return validators.extend(validator_class, {"properties": set_defaults})

schema = {"type": "object", "required": ["patient_id"],
          "properties": {"patient_id": {"type": "integer"}, "status": {"enum": ["Open", "Closed"], "default": "Open"},
                         "priority": {"type": "integer", "minimum": 1, "maximum": 5, "default": 3}}}
payload = {"patient_id": 101}
extend_with_default(Draft202012Validator)(schema).validate(payload)
print(payload)
```

Output:

```text
{'patient_id': 101, 'status': 'Open', 'priority': 3}
```

### JSCH-A15 · Schema evolution check

Detect breaking changes between two schema versions: a field newly required, a removed property, a narrowed enum or a changed type is
breaking; a new optional property is not. Compare v1 and v2 of a claim schema.

```python
v1 = {"required": ["claim_id", "billed"], "properties": {"claim_id": {"type": "string"}, "billed": {"type": "number"},
                                                         "status": {"enum": ["Paid", "Denied", "Pending"]}}}
v2 = {"required": ["claim_id", "billed", "payer"], "properties": {"claim_id": {"type": "string"}, "billed": {"type": "string"},
                                                                  "status": {"enum": ["Paid", "Denied"]},
                                                                  "payer": {"type": "string"}, "notes": {"type": "string"}}}

def breaking(old, new):
    issues = [f"newly required: {f}" for f in set(new["required"]) - set(old["required"])]
    for name, spec in old["properties"].items():
        if name not in new["properties"]:
            issues.append(f"removed: {name}")
            continue
        ns = new["properties"][name]
        if spec.get("type") != ns.get("type"):
            issues.append(f"type changed: {name}")
        if "enum" in spec and set(ns.get("enum", spec["enum"])) < set(spec["enum"]):
            issues.append(f"enum narrowed: {name}")
    return sorted(issues)

print(breaking(v1, v2))
```

Output:

```text
['enum narrowed: status', 'newly required: payer', 'type changed: billed']
```

## Expert

### JSCH-E01 · Conditional schemas (if/then/else, dependentRequired, oneOf)

Write one Draft 2020-12 schema for a claim where: `status` is `Paid`, `Denied` or `Pending`; **if** status is `Paid`
**then** `paid` must be > 0 and `paid_date` is required; **if** status is `Denied` then `denial_code` is required and
`paid` must be exactly 0;
`dependentRequired`: if `appeal_id` is present then `appeal_date` is required; `payer` is `oneOf` a known payer name
or an object `{"name": ..., "plan_id": ...}`. Return the sorted list of failing JSON paths + keywords for each test
document.

Acceptance checks:

```python
ok = {"claim_id": "C-5001", "payer": "Medicare", "billed": 180.0, "paid": 144.0, "status": "Paid", "paid_date": "2024-02-01"}
assert errors_of(ok) == []
assert errors_of({k: v for k, v in ok.items() if k != "paid_date"}) == [("$", "required")]
assert errors_of({**ok, "status": "Denied"}) == [("$", "required"), ("$.paid", "const")]
assert errors_of({**ok, "appeal_id": "A1"}) == [("$", "dependentRequired")]
assert errors_of({**ok, "payer": {"name": "Aetna", "plan_id": "PPO-1"}}) == []
assert errors_of({**ok, "payer": "Humana"}) == [("$.payer", "oneOf")]
```

```python
from jsonschema import Draft202012Validator

CLAIM_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["claim_id", "payer", "billed", "paid", "status"],
    "properties": {
        "claim_id": {"type": "string", "pattern": "^C-[0-9]{4}$"},
        "payer": {"oneOf": [
            {"enum": ["Medicare", "Medicaid", "Aetna", "Cigna"]},
            {"type": "object", "required": ["name", "plan_id"],
             "properties": {"name": {"type": "string"}, "plan_id": {"type": "string"}},
             "additionalProperties": False}]},
        "billed": {"type": "number", "minimum": 0},
        "paid": {"type": "number", "minimum": 0},
        "status": {"enum": ["Paid", "Denied", "Pending"]},
        "paid_date": {"type": "string", "format": "date"},
        "denial_code": {"type": "string"},
        "appeal_id": {"type": "string"},
        "appeal_date": {"type": "string"},
    },
    "dependentRequired": {"appeal_id": ["appeal_date"]},
    "allOf": [
        {"if": {"properties": {"status": {"const": "Paid"}}},
         "then": {"required": ["paid_date"], "properties": {"paid": {"exclusiveMinimum": 0}}}},
        {"if": {"properties": {"status": {"const": "Denied"}}},
         "then": {"required": ["denial_code"], "properties": {"paid": {"const": 0}}}},
    ],
}
validator = Draft202012Validator(CLAIM_SCHEMA)

def errors_of(doc):
    return sorted((e.json_path, e.validator) for e in validator.iter_errors(doc))

ok = {"claim_id": "C-5001", "payer": "Medicare", "billed": 180.0, "paid": 144.0, "status": "Paid",
      "paid_date": "2024-02-01"}
assert errors_of(ok) == []
assert errors_of({k: v for k, v in ok.items() if k != "paid_date"}) == [("$", "required")]
assert errors_of({**ok, "status": "Denied"}) == [("$", "required"), ("$.paid", "const")]
assert errors_of({**ok, "appeal_id": "A1"}) == [("$", "dependentRequired")]
assert errors_of({**ok, "payer": {"name": "Aetna", "plan_id": "PPO-1"}}) == []
assert errors_of({**ok, "payer": "Humana"}) == [("$.payer", "oneOf")]
for e in validator.iter_errors({**ok, "status": "Denied", "appeal_id": "A1"}):
    print(e.json_path, e.validator, "-", e.message)
```

Output:

```text
$ dependentRequired - 'appeal_date' is a dependency of 'appeal_id'
$ required - 'denial_code' is a required property
$.paid const - 0 was expected
```

### JSCH-E02 · $ref and $defs (a reusable schema registry)

Split the patient schema into separate documents that reference each other by URI: `https://amerimed.example/address`,
`https://amerimed.example/contact` and `https://amerimed.example/patient` (which `$ref`s the other two and uses
`$defs` for a local `isoDate`). Load them into a `referencing.Registry` and validate PATIENTS documents with a nested
address. Show that a broken reference raises `referencing.exceptions.Unresolvable` (wrapped by jsonschema).

Acceptance checks:

```python
v = patient_validator()
doc = {"patient_id": 101, "name": "Maria Lopez", "dob": "1984-03-12",
       "address": {"state": "TX", "zip": "78701"}, "contact": {"phone": "512-555-0101", "email": None}}
assert list(v.iter_errors(doc)) == []
bad = {**doc, "dob": "12/03/1984", "address": {"state": "Texas"}, "contact": {"phone": "5551234"}}
assert sorted(e.json_path for e in v.iter_errors(bad)) == ["$.address", "$.address.state", "$.contact.phone", "$.dob"]
```

```python
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.exceptions import Unresolvable

D = "https://json-schema.org/draft/2020-12/schema"
ADDRESS = {"$schema": D, "$id": "https://amerimed.example/address", "type": "object",
           "required": ["state", "zip"],
           "properties": {"state": {"type": "string", "pattern": "^[A-Z]{2}$"},
                          "zip": {"type": "string", "pattern": "^[0-9]{5}$"}}}
CONTACT = {"$schema": D, "$id": "https://amerimed.example/contact", "type": "object",
           "properties": {"phone": {"type": ["string", "null"], "pattern": "^[0-9]{3}-[0-9]{3}-[0-9]{4}$"},
                          "email": {"type": ["string", "null"]}}}
PATIENT = {"$schema": D, "$id": "https://amerimed.example/patient", "type": "object",
           "required": ["patient_id", "name", "dob"],
           "$defs": {"isoDate": {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}},
           "properties": {"patient_id": {"type": "integer"}, "name": {"type": "string", "minLength": 1},
                          "dob": {"$ref": "#/$defs/isoDate"},
                          "address": {"$ref": "https://amerimed.example/address"},
                          "contact": {"$ref": "contact"}}}  # relative to the patient's $id

def patient_validator(schemas=(ADDRESS, CONTACT, PATIENT)):
    registry = Registry().with_resources((s["$id"], Resource.from_contents(s)) for s in schemas)
    return Draft202012Validator(PATIENT, registry=registry)

v = patient_validator()
doc = {"patient_id": 101, "name": "Maria Lopez", "dob": "1984-03-12",
       "address": {"state": "TX", "zip": "78701"}, "contact": {"phone": "512-555-0101", "email": None}}
assert list(v.iter_errors(doc)) == []
bad = {**doc, "dob": "12/03/1984", "address": {"state": "Texas"}, "contact": {"phone": "5551234"}}
for e in sorted(v.iter_errors(bad), key=lambda e: e.json_path):
    print(e.json_path, "-", e.message)
assert sorted(e.json_path for e in v.iter_errors(bad)) == ["$.address", "$.address.state", "$.contact.phone",
                                                            "$.dob"]
try:
    list(patient_validator((ADDRESS, PATIENT)).iter_errors(doc))  # contact schema missing
    raise AssertionError
except Exception as e:  # jsonschema wraps it in _WrappedReferencingError
    assert isinstance(e, Unresolvable)
    print("Unresolvable:", e)
```

Output:

```text
$.address - 'zip' is a required property
$.address.state - 'Texas' does not match '^[A-Z]{2}$'
$.contact.phone - '5551234' does not match '^[0-9]{3}-[0-9]{3}-[0-9]{4}$'
$.dob - '12/03/1984' does not match '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
Unresolvable: Unresolvable: contact
```

### JSCH-E03 · Custom validation (custom keywords and format checkers)

Extend jsonschema with: a **format checker** for `"npi"` (10-digit US National Provider Identifier with a valid Luhn
check digit using the `80840` prefix rule) and `"icd10"`; and a **custom keyword**
`"dateOrder": ["admit", "discharge"]` for objects, meaning the second date field must not be before the first. Build the validator with `jsonschema.validators.extend` and validate encounters.

Acceptance checks:

```python
v = encounter_validator()
good = {"npi": "1234567893", "dx": "E11.9", "admit": "2024-02-11", "discharge": "2024-02-14"}
assert list(v.iter_errors(good)) == []
bad = {"npi": "1234567890", "dx": "XYZ", "admit": "2024-02-14", "discharge": "2024-02-11"}
assert sorted(e.validator for e in v.iter_errors(bad)) == ["dateOrder", "format", "format"]
assert is_valid_npi("1245319599") and not is_valid_npi("124531959")
```

```python
import re
from jsonschema import Draft202012Validator, FormatChecker, ValidationError, validators

def is_valid_npi(value):
    if not re.fullmatch(r"\d{10}", value or ""):
        return False
    digits = [int(d) for d in "80840" + value[:-1]]
    total = 0
    for i, d in enumerate(reversed(digits)):  # Luhn: double every second digit from the right
        if i % 2 == 0:
            d *= 2
            d = d - 9 if d > 9 else d
        total += d
    return (10 - total % 10) % 10 == int(value[-1])

checker = FormatChecker()
checker.checks("npi")(is_valid_npi)
checker.checks("icd10")(lambda v: bool(re.fullmatch(r"[A-TV-Z][0-9][0-9AB](\.[0-9A-Z]{1,4})?", v)))

def date_order(validator, fields, instance, schema):
    first, second = fields
    if validator.is_type(instance, "object") and first in instance and second in instance:
        if instance[second] < instance[first]:
            yield ValidationError(f"{second} {instance[second]} is before {first} {instance[first]}")

AmeriMedValidator = validators.extend(Draft202012Validator, {"dateOrder": date_order})

SCHEMA = {"type": "object",
          "properties": {"npi": {"type": "string", "format": "npi"},
                         "dx": {"type": "string", "format": "icd10"},
                         "admit": {"type": "string", "format": "date"},
                         "discharge": {"type": "string", "format": "date"}},
          "dateOrder": ["admit", "discharge"]}

def encounter_validator():
    return AmeriMedValidator(SCHEMA, format_checker=checker)

v = encounter_validator()
good = {"npi": "1234567893", "dx": "E11.9", "admit": "2024-02-11", "discharge": "2024-02-14"}
assert list(v.iter_errors(good)) == []
bad = {"npi": "1234567890", "dx": "XYZ", "admit": "2024-02-14", "discharge": "2024-02-11"}
for e in v.iter_errors(bad):
    print(e.validator, "-", e.message)
assert sorted(e.validator for e in v.iter_errors(bad)) == ["dateOrder", "format", "format"]
assert is_valid_npi("1245319599") and not is_valid_npi("124531959")
```

Output:

```text
format - '1234567890' is not a 'npi'
format - 'XYZ' is not a 'icd10'
dateOrder - discharge 2024-02-11 is before admit 2024-02-14
```

### JSCH-E04 · Validator classes and iter_errors (human-friendly error reports)

Raw jsonschema messages are hard for clinic staff. Write `friendly_errors(validator, doc)` that walks
`iter_errors`, descends into `oneOf`/`anyOf` failures via `error.context` and picks the **best match**
(`jsonschema.exceptions.best_match` for the summary), and turns each leaf error into a sentence using a small
message table keyed by `error.validator` (`required`, `type`, `enum`, `minimum`, `maxLength`, `pattern`), falling back
to the raw message. Paths use dotted field names (`encounters[1].charge`). Test it with this schema:

```python
SCHEMA = {"type": "object", "required": ["patient_id", "name"],
          "properties": {
              "patient_id": {"type": "integer"},
              "name": {"type": "string", "minLength": 1},
              "encounters": {"type": "array", "items": {
                  "type": "object", "required": ["charge", "type"],
                  "properties": {"charge": {"type": "number", "minimum": 0},
                                 "type": {"enum": ["Emergency", "Inpatient", "Outpatient"]}}}}}}
```

Acceptance checks:

```python
from jsonschema import Draft202012Validator
doc = {"patient_id": "101", "name": "", "encounters": [{"charge": 180.0, "type": "Outpatient"},
                                                       {"charge": -5, "type": "Walk-in"}]}
msgs = friendly_errors(Draft202012Validator(SCHEMA), doc)
assert msgs == ["encounters[1].charge must be at least 0 (got -5).",
                "encounters[1].type must be one of Emergency, Inpatient, Outpatient (got 'Walk-in').",
                "name must not be empty.",
                "patient_id must be a whole number (got '101')."]
assert best_summary(Draft202012Validator(SCHEMA), doc).startswith("patient_id")
```

```python
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

SCHEMA = {"type": "object", "required": ["patient_id", "name"],
          "properties": {
              "patient_id": {"type": "integer"},
              "name": {"type": "string", "minLength": 1},
              "encounters": {"type": "array", "items": {
                  "type": "object", "required": ["charge", "type"],
                  "properties": {"charge": {"type": "number", "minimum": 0},
                                 "type": {"enum": ["Emergency", "Inpatient", "Outpatient"]}}}}}}

TYPE_NAMES = {"integer": "a whole number", "number": "a number", "string": "text", "object": "an object",
              "array": "a list", "boolean": "true or false"}

def dotted(path):
    out = ""
    for part in path:
        out += f"[{part}]" if isinstance(part, int) else (f".{part}" if out else part)
    return out or "document"

def sentence(e):
    where = dotted(e.absolute_path)
    v = e.validator
    if v == "required":
        return f"{e.message.split(' ')[0].strip(chr(39))} is required."
    if v == "type":
        return f"{where} must be {TYPE_NAMES.get(e.validator_value, e.validator_value)} (got {e.instance!r})."
    if v == "enum":
        return f"{where} must be one of {', '.join(e.validator_value)} (got {e.instance!r})."
    if v == "minimum":
        return f"{where} must be at least {e.validator_value} (got {e.instance!r})."
    if v == "minLength" and e.validator_value == 1:
        return f"{where} must not be empty."
    if v == "maxLength":
        return f"{where} must be at most {e.validator_value} characters."
    if v == "pattern":
        return f"{where} has the wrong format."
    return f"{where}: {e.message}"

def leaves(errors):
    for e in errors:
        if e.context:
            yield from leaves([best_match(e.context)])
        else:
            yield e

def friendly_errors(validator, doc):
    return sorted(sentence(e) for e in leaves(validator.iter_errors(doc)))

def best_summary(validator, doc):
    return sentence(best_match(validator.iter_errors(doc)))

doc = {"patient_id": "101", "name": "", "encounters": [{"charge": 180.0, "type": "Outpatient"},
                                                       {"charge": -5, "type": "Walk-in"}]}
msgs = friendly_errors(Draft202012Validator(SCHEMA), doc)
print("\n".join(msgs))
print("summary:", best_summary(Draft202012Validator(SCHEMA), doc))
assert msgs == ["encounters[1].charge must be at least 0 (got -5).",
                "encounters[1].type must be one of Emergency, Inpatient, Outpatient (got 'Walk-in').",
                "name must not be empty.",
                "patient_id must be a whole number (got '101')."]
assert best_summary(Draft202012Validator(SCHEMA), doc).startswith("patient_id")
```

Output:

```text
encounters[1].charge must be at least 0 (got -5).
encounters[1].type must be one of Emergency, Inpatient, Outpatient (got 'Walk-in').
name must not be empty.
patient_id must be a whole number (got '101').
summary: patient_id must be a whole number (got '101').
```

### JSCH-E05 · Writing JSON Schemas (generating a schema from data)

Write `infer_schema(records)` that generates a Draft 2020-12 schema from sample data such as PATIENTS: field types
(`integer`, `number`, `string`, `boolean`, with `"null"` added when a field is sometimes `None`), `required` = fields
present and non-null in every record, `enum` for string fields with at most 5 distinct values that repeat, and a
`pattern` for strings that all look like ISO dates. Then validate PATIENTS against the inferred schema (must pass) and a
mutated record (must fail).

Acceptance checks:

```python
from jsonschema import Draft202012Validator
from amerimed import PATIENTS
s = infer_schema(PATIENTS)
assert s["properties"]["email"]["type"] == ["string", "null"] and "email" not in s["required"]
assert s["properties"]["region"]["enum"] == ["North", "South", "West"]
assert s["properties"]["dob"]["pattern"] == "^\\d{4}-\\d{2}-\\d{2}$"
assert s["properties"]["patient_id"]["type"] == "integer" and "name" in s["required"]
v = Draft202012Validator(s)
assert all(v.is_valid(p) for p in PATIENTS)
assert not v.is_valid({**PATIENTS[0], "region": "East"})
```

```python
import re
from jsonschema import Draft202012Validator
from amerimed import PATIENTS

def json_type(v):
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, int):
        return "integer"
    if isinstance(v, float):
        return "number"
    return "string"

def infer_schema(records):
    fields = list(dict.fromkeys(k for r in records for k in r))
    props, required = {}, []
    for f in fields:
        values = [r.get(f) for r in records]
        present = [v for v in values if v is not None]
        types = sorted({json_type(v) for v in present})
        if "integer" in types and "number" in types:
            types.remove("integer")
        prop = {"type": types[0] if len(types) == 1 else types}
        if len(present) < len(records):
            prop["type"] = [*([prop["type"]] if isinstance(prop["type"], str) else prop["type"]), "null"]
        else:
            required.append(f)
        if types == ["string"]:
            distinct = sorted(set(present))
            if len(distinct) <= 5 and len(distinct) < len(present):
                prop["enum"] = distinct
            elif all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) for v in present):
                prop["pattern"] = r"^\d{4}-\d{2}-\d{2}$"
        props[f] = prop
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object",
            "properties": props, "required": required}

s = infer_schema(PATIENTS)
for k, v in s["properties"].items():
    print(k, v)
assert s["properties"]["email"]["type"] == ["string", "null"] and "email" not in s["required"]
assert s["properties"]["region"]["enum"] == ["North", "South", "West"]
assert s["properties"]["dob"]["pattern"] == "^\\d{4}-\\d{2}-\\d{2}$"
assert s["properties"]["patient_id"]["type"] == "integer" and "name" in s["required"]
v = Draft202012Validator(s)
assert all(v.is_valid(p) for p in PATIENTS)
assert not v.is_valid({**PATIENTS[0], "region": "East"})
```

Output:

```text
patient_id {'type': 'integer'}
name {'type': 'string'}
dob {'type': 'string', 'pattern': '^\\d{4}-\\d{2}-\\d{2}$'}
gender {'type': 'string', 'enum': ['F', 'M']}
state {'type': 'string', 'enum': ['CA', 'FL', 'IL', 'NY', 'TX']}
region {'type': 'string', 'enum': ['North', 'South', 'West']}
insurance {'type': 'string', 'enum': ['Aetna', 'Cigna', 'Medicaid', 'Medicare', 'Self-Pay']}
phone {'type': ['string', 'null']}
email {'type': ['string', 'null']}
```
