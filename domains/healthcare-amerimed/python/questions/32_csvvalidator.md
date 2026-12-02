# 32 · CSV Schema Validation (csvvalidator)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/csvvalidator](https://github.com/tinitiateprime/python/tree/main/python-libraries/csvvalidator)

Subtopics: defining a CSVValidator with expected header fields, value checks (`add_value_check`), header checks, record checks, unique checks, running `validate` and writing a validation log. Several answers also show the same rules in plain Python so you understand what the library does.

Python 3 note: csvvalidator was written for Python 2. Before calling `add_unique_check`, add `import csvvalidator; csvvalidator.basestring = str`.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install csvvalidator`

## Beginner

### CSVV-B01 · Creating a validator

Create a `CSVValidator` for the fields `("patient_id", "name", "state")` and add a header check. Validate a file with the right header.
Print the number of problems (0).

### CSVV-B02 · Header check

Validate a file whose header is wrong (`id,name,state`) and print the problem's `code` and `message`.

### CSVV-B03 · Value check

Add a value check that `patient_id` is an int (`add_value_check("patient_id", int)`). Validate PATIENTS plus a row with id `"10x"`.

### CSVV-B04 · Value check with enumeration

Use `csvvalidator.enumeration` to check `state` is one of `TX, NY, IL, CA, FL`. Add a bad row with state `ZZ`.

### CSVV-B05 · Value check with match_pattern

Use `match_pattern` to check `dob` looks like `YYYY-MM-DD`. Add a row with dob `03/12/1984`.

### CSVV-B06 · Value check with datetime_string

Use `datetime_string("%Y-%m-%d")` to reject an impossible date like `1984-02-30`.

### CSVV-B07 · Unique check

Add a unique check on `patient_id` and validate a file with a duplicated id 101.

### CSVV-B08 · Record length check

Add a record length check and validate a file where one row has too few columns.

### CSVV-B09 · Number range

Use `number_range_inclusive(0, 10000, float)` to check claim `billed` amounts. Include a bad row with `-5`.

### CSVV-B10 · Problem dictionary

Print all keys of one problem dict returned by `validate` to see what information you get (code, message, row, field, value...).

### CSVV-B11 · Plain Python equivalent

Without the library, write a plain-Python header check: compare the CSV header with the expected field list and print missing and extra
columns.

### CSVV-B12 · Validation log

Write every problem as a line `row=<row> field=<field> value=<value> message=<message>` to `validation.log` and print it.

### CSVV-B13 · Summarize

Summarise problems by code with `collections.Counter`, printing `code: count (message)`. (The library's own `write_problems` helper
uses Python 2 dict methods and crashes on Python 3, so build the summary yourself.)

### CSVV-B14 · Validation result

Return `True/False` from a function `is_valid(path)` depending on whether the validator found any problems; test with a good and a bad file.

### CSVV-B15 · Multiple fields

Add value checks for several fields at once by looping over a dict `{field: checker}` (patient_id int, gender M/F, region one of 4).

## Intermediate

### CSVV-I01 · Record check

Add a record check (a function receiving the whole row dict) that raises `RecordError` when `paid > billed` for claims.

### CSVV-I02 · Custom value checks

Write a custom value checker function for US phone numbers (raise `ValueError` if invalid; allow empty) and use it with
`add_value_check`.

### CSVV-I03 · Composite unique check

Add a unique check on a combination of fields `("patient_id", "date")` for VITALS so the same patient can't have two readings on the
same day.

### CSVV-I04 · Optional fields

Allow empty values for optional fields: write a wrapper `optional(checker)` that skips the check when the value is empty, and use it for
`email` (must contain `@` when present).

### CSVV-I05 · Limiting problems

Validate a 1,000-row file with many errors but stop after the first 5 problems using `validate(..., limit=5)`.

### CSVV-I06 · Summarize problems

Group validation problems by `(field, code)` with a Counter to produce a summary table, for a file containing several kinds of errors.

### CSVV-I07 · Cross-file check

Validate that every `patient_id` in an encounters CSV exists in the patients CSV (referential integrity) using a record check that
closes over a set of known ids.

### CSVV-I08 · Plain Python validator

Implement a minimal validator class in plain Python with `add_value_check(field, fn, code)`, `add_unique_check(field)` and
`validate(rows)` returning problem dicts like csvvalidator. Use it on PATIENTS with a duplicate.

### CSVV-I09 · Header strictness

Compare strict header checking with tolerant checking: strip spaces and lower-case header names before validating, so `" Patient_ID"`
matches `patient_id`. Show the tolerant version passes.

### CSVV-I10 · Date logic checks

Add a record check that encounter dates are not in the future (relative to 2024-06-01) and not before the patient's dob (join with
PATIENTS).

### CSVV-I11 · Validation context

Each problem includes a `context` you pass to `validate(..., context=...)`. Validate two files with contexts `{"file": name}` and print
which file each problem came from.

### CSVV-I12 · Skip checks

Use `add_skip(fn)` to skip validating rows that are marked as test data (`name` starts with `TEST`).

### CSVV-I13 · Exit codes

Write a validation script function `main(path)` that prints problems and returns exit code 0 (valid) or 1 (invalid), as a CI pipeline
would expect.

### CSVV-I14 · Numeric precision

Validate that money columns have at most 2 decimal places using `decimal.Decimal` in a custom check (`"144.001"` should fail).

### CSVV-I15 · Reusable validator factory

Write `build_validator(spec)` that creates a CSVValidator from a declarative spec dict
`{"fields": [...], "values": {field: check}, "unique": [...]}`. Build validators for patients and claims from specs.

## Advanced

### CSVV-A01 · Full pipeline

Build a complete validation pipeline for an encounters upload: header, record length, types (ids int, date ISO, charge float or empty),
enumerations (type, status), uniqueness of encounter_id, referential integrity with PATIENTS/PROVIDERS and a business rule (Closed
encounters must have a charge). Print a summarised report.

### CSVV-A02 · Streaming validation

Validate a 200,000-row file in a streaming way and report the time and number of problems, then compare speed with a plain-Python loop
doing the same int + enumeration checks.

### CSVV-A03 · Error report for users

Turn raw problems into a user-friendly HTML table report (`report.html`) with row, column, value and a human message; escape values
with `html.escape` because the CSV may contain `<script>`.

### CSVV-A04 · Auto-fix

After validation, auto-fix the fixable problems (trim spaces, upper-case states, convert `MM/DD/YYYY` dates to ISO) and re-validate to
show only unfixable problems remain. Write the fixed file.

### CSVV-A05 · Validation as tests

Express data-quality rules as pytest-style test functions that run csvvalidator over a file and assert no problems; run them manually
and report pass/fail per rule.

### CSVV-A06 · Severity levels

Add severity to rules (`ERROR` blocks the load, `WARNING` only reports). Missing email is a WARNING, bad patient_id an ERROR. Decide
whether the file can be loaded.

### CSVV-A07 · Statistical checks

Add a statistical record check: flag claims whose `billed` is more than 3 standard deviations from the payer's mean (computed in a first
pass). Generate 200 claims with two outliers.

### CSVV-A08 · Schema from metadata

Generate csvvalidator checks automatically from a JSON metadata file describing columns (`type`, `required`, `allowed`, `pattern`), so
data stewards can change rules without code. Validate CLAIMS with a couple of bad rows.

### CSVV-A09 · Comparing libraries

Validate the same file with csvvalidator and with `jsonschema` (convert each row to a typed dict and validate against a JSON Schema).
Show both find the same bad rows.

### CSVV-A10 · Incremental validation

Validate only new rows appended since the last run: store the last validated row count in a state file and validate the tail of the file
on the next run (keeping uniqueness across runs by also storing seen ids).

### CSVV-A11 · Validating encodings and BOM

Real uploads may be in Windows-1252 or have a UTF-8 BOM, which breaks the header check (`\ufeffpatient_id`). Detect the BOM, decode
correctly (try utf-8-sig then cp1252), and validate.

### CSVV-A12 · Quarantine bad rows

Split an upload into `clean.csv` and `quarantine.csv` (with an extra `errors` column listing problems per row), using the problem
`row` numbers from csvvalidator.

### CSVV-A13 · Configurable thresholds

Reject the whole file only when more than X% of rows have errors (configurable, e.g. 5%); otherwise accept and quarantine. Test with 2%
and 10% error rates on generated data.

### CSVV-A14 · Library maintenance risk

csvvalidator is unmaintained (Python 2 code paths). Write a thin adapter `Validator` with the same `add_value_check` / `add_unique_check`
/ `validate` API that delegates to csvvalidator when it works and falls back to your own implementation for unique checks, so the rest of
your code doesn't depend on the library's quirks. Show both paths produce the same problems.

### CSVV-A15 · Documentation

Generate a human-readable data dictionary (Markdown table) from your validator configuration (column, rule, error code) so the rules
are documented automatically. Use the declarative spec approach.
