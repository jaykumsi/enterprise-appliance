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
