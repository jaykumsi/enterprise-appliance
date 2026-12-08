# 34 · JSON Schema Validation (jsonschema)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/jsonschema](https://github.com/tinitiateprime/python/tree/main/python-libraries/jsonschema)

Subtopics: writing JSON Schemas (types, required, properties, enums, patterns, ranges, arrays, nested objects), `jsonschema.validate`, validator classes and `iter_errors`, formats, `$ref`/`$defs` and custom validation.

Some questions refer to **PATIENT_SCHEMA**; copy it into your answer:

```python
PATIENT_SCHEMA = {
    "type": "object",
    "required": [
        "patient_id",
        "name",
        "dob",
        "state"
    ],
    "properties": {
        "patient_id": {
            "type": "integer",
            "minimum": 1
        },
        "name": {
            "type": "string",
            "minLength": 3
        },
        "dob": {
            "type": "string",
            "pattern": "^\\d{4}-\\d{2}-\\d{2}$"
        },
        "state": {
            "type": "string",
            "enum": [
                "TX",
                "NY",
                "IL",
                "CA",
                "FL"
            ]
        },
        "email": {
            "type": [
                "string",
                "null"
            ]
        }
    }
}
```

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install jsonschema`

## Beginner

### JSCH-B01 · validate

Write a schema requiring an object with an integer `patient_id` and a string `name`. Validate `PATIENTS[0]` with `jsonschema.validate`
(no exception means valid).

### JSCH-B02 · ValidationError

Validate `{"patient_id": "101", "name": "Maria"}` against the same schema and catch `jsonschema.ValidationError`; print `e.message`.

### JSCH-B03 · required

Show the error for a missing required field: validate `{"name": "Maria"}`.

### JSCH-B04 · enum

Use `enum` to allow only claim statuses Paid, Denied, Pending. Validate all CLAIMS and one claim with status `"Lost"`.

### JSCH-B05 · Numeric ranges

Use `minimum`/`maximum` for systolic (70-250) and `exclusiveMinimum: 0` for billed. Validate a vitals object with systolic 300.

### JSCH-B06 · String constraints

Use `pattern` for claim ids (`^C-\d{4}$`) and `minLength`/`maxLength` for state codes (exactly 2). Validate a bad claim id `"X-1"`.

### JSCH-B07 · Nullable fields

Allow `email` to be a string or null with `"type": ["string", "null"]`. Validate every patient in PATIENTS against PATIENT_SCHEMA style
rules (copy the schema into your answer).

### JSCH-B08 · Arrays

Write a schema for an array of drug names (strings, at least 1 item, unique). Validate `["Metformin", "Lisinopril"]` and
`["Metformin", "Metformin"]`.

### JSCH-B09 · Nested objects

Validate a nested patient with an `address` object that requires `city` and a 5-digit `zip`. Use a bad zip `"787"`.

### JSCH-B10 · additionalProperties

Use `"additionalProperties": false` so unknown fields are rejected. Validate a vitals object with a typo field `"sytolic"`.

### JSCH-B11 · Validator class

Create a `Draft202012Validator(schema)` and use `is_valid()` to check several claims without exceptions.

### JSCH-B12 · Schema check

Check that a schema itself is valid with `Draft202012Validator.check_schema`, and catch `SchemaError` for `{"type": "integr"}`.

### JSCH-B13 · Validating JSON text

Load a JSON string with `json.loads`, then validate it with jsonschema. Show both steps' errors: invalid JSON vs invalid data.

### JSCH-B14 · const and default

Use `const` to require `"resourceType": "Patient"` and show that `default` is only documentation (jsonschema does not fill defaults).

### JSCH-B15 · Validate a list

Validate every encounter in ENCOUNTERS against a schema where `charge` is a number or null and `type` is an enum. Count valid rows.

## Intermediate

### JSCH-I01 · iter_errors

Collect ALL errors for an invalid patient (not just the first) with `iter_errors`, printing the JSON path and message of each.

### JSCH-I02 · $defs and $ref

Define reusable `$defs` for `money` (number >= 0, multipleOf 0.01) and `claimId`, and reference them with `$ref` in a claim schema.
Validate CLAIMS.

### JSCH-I03 · Arrays of objects

Validate a whole patient document with an `encounters` array whose items must have `encounter_id` (int) and `type` (enum). Show the
path of an error inside the array.

### JSCH-I04 · Conditional schemas

Use `if`/`then` so that when `status` is `"Denied"`, a `denial_reason` string is required. Validate a denied claim with and without
the reason.

### JSCH-I05 · Formats

Use `format: "date"` and `format: "email"` with `FormatChecker()` (formats are NOT checked unless you pass a format checker). Validate
good and bad values.

### JSCH-I06 · oneOf / anyOf

Model a payment that is either a card payment (`method: card`, `last4`) or an insurance payment (`method: insurance`, `payer`) with
`oneOf`. Validate examples including one that matches neither.

### JSCH-I07 · Error reporting

Turn jsonschema errors into a friendly list of `{"field": "address.zip", "problem": "..."}` dicts for an API response.

### JSCH-I08 · Schema from file

Store PATIENT_SCHEMA (copy it into the answer) in `patient.schema.json`, load it, and validate a batch of patients from a JSON file.

### JSCH-I09 · Dependent fields

Use `dependentRequired` so that if `insurance_id` is present then `insurance` must be too, and `dependentSchemas` so that when `discharge_date`
exists the `status` must be `"Closed"`.

### JSCH-I10 · patternProperties

Validate a lab results object where keys are test codes matching `^[A-Z0-9]{2,6}$` and values are numbers, using `patternProperties`
and `additionalProperties: false`.

### JSCH-I11 · Best match

When several branches of `anyOf` fail, use `jsonschema.exceptions.best_match` to report the most relevant error.

### JSCH-I12 · Validating API payloads

Write `create_encounter(payload)` that validates a JSON payload against an encounter schema and returns `(201, record)` or `(422,
errors)`. Test with a good and a bad payload.

### JSCH-I13 · Array constraints

Use `contains` with `minContains` to require that a care team array includes at least one item with `role: "physician"`, and `maxItems` 5.

### JSCH-I14 · Draft versions

Use `jsonschema.validators.validator_for(schema)` to pick the right validator class from a schema's `$schema` URI (Draft 7 vs 2020-12)
and print the class names.

### JSCH-I15 · Validating CSV rows

Convert CSV rows (strings) to typed dicts and validate them with a schema, reporting row numbers with errors. Use CLAIMS written to CSV
plus one bad row.

## Advanced

### JSCH-A01 · Custom format checker

Register custom formats on a `FormatChecker`: `"icd10"` (must exist in ICD10_CODES) and `"npi"` (10 digits passing the Luhn check with
prefix 80840). Validate a diagnosis payload.

### JSCH-A02 · Custom keyword

Extend a validator with a custom keyword `"maxDecimals": 2` using `jsonschema.validators.extend`, so money values with more than 2
decimals fail.

### JSCH-A03 · Cross-field rules

JSON Schema can't easily compare two fields (paid <= billed). Combine schema validation with a Python rule layer: validate structure first,
then run business rules only if the structure is valid. Return combined errors for several claims.

### JSCH-A04 · Schema registry with $id

Build a small schema registry with `referencing.Registry` where `patient.json` references `address.json` by `$id`. Validate a patient with
a nested address.

### JSCH-A05 · Generating schemas

Generate a JSON Schema automatically from sample records (infer types, nullability from None values, required = keys present in all
samples). Generate one for PATIENTS and validate all patients against it.

### JSCH-A06 · Performance

Validate 20,000 records with a compiled validator object vs calling `jsonschema.validate` each time (which re-checks the schema). Print
whether reusing the validator was faster.

### JSCH-A07 · Versioned schemas

Support multiple API versions: payloads carry `"schema_version"`; pick the matching schema from a dict (v1 requires `name`, v2 requires
`first`/`last`), validate, and reject unknown versions.

### JSCH-A08 · Schema for FHIR-like resource

Write a schema for a simplified FHIR `Patient` (resourceType const, `id` string, `name` array of `{family, given[]}` with minItems 1,
`gender` enum, `birthDate` date format, optional `telecom` array of `{system: phone|email, value}`). Validate a good and a bad resource.

### JSCH-A09 · Data contracts in pipelines

Use JSON Schema as a data contract between pipeline stages: stage 1 produces records, a decorator `@produces(schema)` validates every
output record and raises with the record index on violation. Show a stage that breaks the contract.

### JSCH-A10 · Testing schemas

Write a table of test cases `(document, should_be_valid)` for PATIENT_SCHEMA (copy it) and run them, reporting any case where the schema
behaves unexpectedly — a "unit test" for the schema itself.

### JSCH-A11 · Partial updates

Validate PATCH payloads: all fields optional but each must still follow its rules, and at least one field must be present
(`minProperties: 1`). Derive the PATCH schema from PATIENT_SCHEMA automatically by removing `required`.

### JSCH-A12 · Localised messages

Map jsonschema error `validator` keywords (`required`, `enum`, `pattern`, `minimum`, `type`) to friendly Spanish/English messages for a
patient portal, using `error.validator` and `error.validator_value`.

### JSCH-A13 · Bulk validation report

Validate a large batch (5,000 generated encounter payloads with ~3% errors) and produce a report: error counts per JSON path + keyword
and the first example row for each.

### JSCH-A14 · Default filling

jsonschema does not insert `default` values. Extend the validator so that validating a document also fills in missing properties that have
a `default` (the documented "extending validators" recipe), then validate an encounter payload missing `status` and `priority`.

### JSCH-A15 · Schema evolution check

Detect breaking changes between two schema versions: a field newly required, a removed property, a narrowed enum or a changed type is
breaking; a new optional property is not. Compare v1 and v2 of a claim schema.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
