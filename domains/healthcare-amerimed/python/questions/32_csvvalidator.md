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

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### CSVV-E01 · Building a validator from a schema

Hard-coding checks does not scale. Write `validator_from_schema(schema)` that builds a `CSVValidator` from a plain dict
`{field: {"type": int|float|str, "required": bool, "choices": [...], "pattern": regex, "min": x, "max": y}}` plus
`"__unique__": [fields]`. **Trap:** csvvalidator throws away the `ValueError` message, so register **one value check
per rule** with its own code (`EX_REQUIRED_<field>`, `EX_TYPE_<field>`, `EX_CHOICES_<field>`, `EX_PATTERN_<field>`,
`EX_RANGE_<field>`). Optional fields accept an empty string; a value of the wrong type should only raise the type
code (the other rules pass). Return problem codes per row number, sorted.

Acceptance checks:

```python
import csv
from amerimed import PATIENTS
schema = {"patient_id": {"type": int, "required": True, "min": 100, "max": 999},
          "name": {"type": str, "required": True},
          "gender": {"type": str, "required": True, "choices": ["M", "F", "X"]},
          "state": {"type": str, "required": True, "pattern": r"[A-Z]{2}"},
          "email": {"type": str, "required": False, "pattern": r"[^@\s]+@[^@\s]+\.[a-z]+"},
          "__unique__": ["patient_id"]}
bad = [{"patient_id": "101", "name": "Dup", "gender": "F", "state": "TX", "email": ""},
       {"patient_id": "abc", "name": "", "gender": "Q", "state": "Texas", "email": "nope"},
       {"patient_id": "1500", "name": "Big", "gender": "M", "state": "ny", "email": "big@example.com"}]
fields = ["patient_id", "name", "gender", "state", "email"]
with open("p.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows({k: p[k] or "" for k in fields} for p in PATIENTS)
    w.writerows(bad)
assert validate_file(validator_from_schema(schema), "p.csv") == {
    10: ["EX_UNIQUE"],
    11: ["EX_CHOICES_gender", "EX_PATTERN_email", "EX_PATTERN_state", "EX_REQUIRED_name", "EX_TYPE_patient_id"],
    12: ["EX_PATTERN_state", "EX_RANGE_patient_id"]}
```

### CSVV-E02 · Record checks (cross-field and referential rules)

Validate a claims CSV with **record checks** that raise `csvvalidator.RecordError(code, message)`:
`EX_PAID_GT_BILLED` (paid > billed), `EX_DENIED_PAID` (Denied but paid > 0), `EX_PAID_ZERO` (status Paid but paid is 0),
and `EX_NO_ENCOUNTER` (encounter_id not in ENCOUNTERS: a referential check using a set captured in a closure).
One record check may raise only one error, so register one check per rule. Return `{claim_id: [codes]}`.

Acceptance checks:

```python
import csv
from amerimed import CLAIMS
extra = [{"claim_id": "C-9001", "encounter_id": 1008, "payer": "Cigna", "billed": 210.0, "paid": 300.0, "status": "Paid"},
         {"claim_id": "C-9002", "encounter_id": 1003, "payer": "Cigna", "billed": 10.0, "paid": 5.0, "status": "Denied"},
         {"claim_id": "C-9003", "encounter_id": 4242, "payer": "Aetna", "billed": 50.0, "paid": 0.0, "status": "Paid"}]
with open("claims.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(CLAIMS[0])); w.writeheader(); w.writerows(CLAIMS + extra)
assert claim_problems("claims.csv") == {"C-9001": ["EX_PAID_GT_BILLED"], "C-9002": ["EX_DENIED_PAID"],
                                        "C-9003": ["EX_NO_ENCOUNTER", "EX_PAID_ZERO"]}
```

### CSVV-E03 · Subclassing CSVValidator (assert and finally_assert methods)

csvvalidator calls every method whose name starts with `assert` on each record (as a dict) and every method starting
with `finally_assert` once at the end. A failing `assert` can carry a `(code, message)` tuple. Subclass
`CSVValidator` as `VitalsValidator` that: checks systolic > diastolic per row (`EX_BP_ORDER`); keeps running state to
flag a patient with more than 2 readings on the same date (`EX_DUP_READING`); and at the end asserts the file had at
least 5 rows (`EX_TOO_FEW_ROWS`) and that fewer than 25% of heart rates were blank (`EX_HR_MISSING`).

Acceptance checks:

```python
import csv
from amerimed import VITALS
def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(VITALS[0])); w.writeheader()
        w.writerows({k: "" if v is None else v for k, v in r.items()} for r in rows)
write("ok.csv", VITALS)
assert run("ok.csv") == []
bad = VITALS[:3] + [dict(VITALS[0], systolic=70, diastolic=90)] * 2 + [dict(VITALS[0], heart_rate=None)] * 2
write("bad.csv", bad)
assert run("bad.csv") == [(5, "EX_BP_ORDER"), (6, "EX_BP_ORDER"), (6, "EX_DUP_READING"), (7, "EX_DUP_READING"),
                          (8, "EX_DUP_READING"), (None, "EX_HR_MISSING")]
write("tiny.csv", VITALS[:2])
assert run("tiny.csv") == [(None, "EX_TOO_FEW_ROWS")]
```

### CSVV-E04 · Validation log (summaries, limits and exit codes)

Write a command-style function `validate_cli(path, validator, max_problems=50, log_path="validation.log")` that:
runs `validate(..., limit=max_problems)` so a terrible file stops early; writes a log with a summary table
(`code count first_rows`) sorted by count desc, then the first 3 examples per code (row, field, value); and returns an
exit code: 0 = clean, 1 = problems found, 2 = stopped at the limit (the file may contain more). Use
`summarize=True` in a second pass only if the limit was not hit, to cross-check the counts.

Test files (columns `patient_id,name,state`): `good.csv` holds the 8 PATIENTS; `many_bad.csv` holds the same 8
plus 30 rows with ids 200-229, names `P0`-`P29` and state `texas`. `make_validator()` checks that patient_id is an
int (`EX_ID`) and state is two capital letters (`EX_STATE`).

Acceptance checks:

```python
from pathlib import Path
assert validate_cli("many_bad.csv", make_validator(), max_problems=10) == 2
assert validate_cli("many_bad.csv", make_validator(), max_problems=100) == 1
log = Path("validation.log").read_text().splitlines()
assert log[0] == "code         count  first_rows" and log[1].startswith("EX_STATE        30  10, 11, 12")
assert validate_cli("good.csv", make_validator()) == 0
```

### CSVV-E05 · Value checks vs plain Python (equivalence testing)

Implement the same PRESCRIPTIONS rules twice: once with csvvalidator (`add_value_check`, `add_value_predicate`,
`add_unique_check`, `add_record_length_check`) and once in plain Python with the `csv` module. Rules: rx_id unique int;
patient_id must exist in PATIENTS; dose_mg a positive int; days between 1 and 365; drug from a formulary list;
every row has exactly 5 fields. Generate 200 random rows (fixed `random.seed(7)`, ~20% broken) and prove both
implementations report **exactly the same set** of `(row, code)` pairs.

Acceptance checks:

```python
make_random_file("rx.csv", 200, seed=7)
lib, plain = with_library("rx.csv"), with_plain_python("rx.csv")
assert lib == plain and len(lib) > 20
assert {code for _, code in lib} <= {"EX_RX_ID", "EX_PATIENT", "EX_DOSE", "EX_DAYS", "EX_DRUG", "EX_UNIQUE", "EX_LENGTH"}
```
