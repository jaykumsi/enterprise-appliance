# 14 · Python Exceptions

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-core-language/python-exceptions](https://github.com/tinitiateprime/python/tree/main/python-core-language/python-exceptions)

Subtopics: handling exceptions (try/except), handling multiple exceptions, else, finally, else + finally, raising exceptions and custom exceptions.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### EXC-B01 · Handling exceptions

Convert the age text `"forty"` to int inside `try/except ValueError` and print a friendly message.

### EXC-B02 · Handling exceptions

Compute the average length of stay `total_days / patients` with `patients = 0`, catching `ZeroDivisionError`.

### EXC-B03 · Handling exceptions

Access `PATIENTS[20]` and catch the `IndexError`; print the error message using `as e`.

### EXC-B04 · Handling exceptions

Look up the key `"blood_type"` in `PATIENTS[0]` and catch the `KeyError`.

### EXC-B05 · Handling exceptions

Add the charge of encounter 1010 (None) to a total of 100 and catch the `TypeError`.

### EXC-B06 · Handling multiple exceptions

Write one `try` with two `except` blocks (ValueError and ZeroDivisionError) to compute `int(dose_text) / int(times_text)` for
the pairs `("500", "2")`, `("500", "0")`, `("abc", "2")`.

### EXC-B07 · Handling multiple exceptions

Catch two exception types in one `except (KeyError, IndexError) as e` block when reading `PATIENTS[i][field]` for
`(0, "name")`, `(0, "fax")` and `(50, "name")`.

### EXC-B08 · Using else

Use `try/except/else`: parse `"72"` as a heart rate; in `else` print `Heart rate saved`.

### EXC-B09 · Using finally

Use `finally` to always print `Closing chart` whether or not the code fails. Run it once with success and once with an error.

### EXC-B10 · Raising exceptions

Write `set_pain_score(score)` that raises `ValueError("pain score must be 0-10")` for values outside 0-10. Call it with 5
and 12 (catch the error).

### EXC-B11 · Raising exceptions

Raise a `TypeError` in `days_supply(days)` when `days` is not an int. Test with 30 and "30".

### EXC-B12 · Custom exceptions

Define `class PatientNotFoundError(Exception)` and raise it from `get_patient(pid)` when the id is not in PATIENTS.
Catch it for 999.

### EXC-B13 · Handling exceptions

Open a file `missing_report.txt` that does not exist and catch `FileNotFoundError`.

### EXC-B14 · Handling exceptions

Show the exception type and message for `"Maria" + 5`, `[1, 2].remove(3)` and `{}["x"]` using a loop over lambdas.

### EXC-B15 · Using else and finally

Combine `try/except/else/finally` to divide a paid amount by a billed amount: print the rate in `else`, the error in `except`
and `done` in `finally`. Use claims C-5001 and a fake claim with billed 0.

## Intermediate

### EXC-I01 · Handling exceptions

Parse every line in INTAKE_LINES into `(int id, name, date, state)`. Bad lines must not stop the loop: collect
`(line_number, error)` for failures and print the good records and the error report.

### EXC-I02 · Exception hierarchy

Show that the order of `except` blocks matters: catching `Exception` before `ValueError` makes the second unreachable.
Print the MRO of `ZeroDivisionError` and `KeyError` to show their parents.

### EXC-I03 · Using finally

Show that `finally` runs even when the function returns inside `try` or raises. Then explain in a comment why you must
never `return` inside `finally` (Python 3.14 even warns about it).

### EXC-I04 · Raising exceptions

Re-raise an exception after logging it: in `load_claim(cid)` catch `KeyError`, print a log line, then `raise` again so the
caller still sees it.

### EXC-I05 · Exception chaining

Convert a low-level error into a domain error with `raise ... from e`: `parse_dose("500mg")` raises
`DoseError("invalid dose '500mg'")` from the ValueError. Print the new error and its `__cause__`.

### EXC-I06 · Custom exceptions

Create an exception hierarchy: `BillingError(Exception)` with children `ClaimDeniedError` and `PayerTimeoutError`. Raise each
from a function and handle both with one `except BillingError` while still printing the specific class.

### EXC-I07 · Custom exceptions

Give a custom exception extra attributes: `InvalidVitalError(field, value, allowed)` with a helpful `__str__`. Validate each
VITALS row (systolic 70-250, heart_rate 30-220 or None, temp 90-110) plus one bad row.

### EXC-I08 · Context managers

Use `with open(...)` to write a file and show that the file is closed even when an exception happens inside the block.

### EXC-I09 · Handling exceptions

Write `safe_float(text, default=None)` and use it to parse a list of lab values `["5.4", "", "N/A", "7.1", "<0.5"]`.
Print how many failed.

### EXC-I10 · assert

Use `assert` to check an internal invariant (claim paid never exceeds billed) for every claim, and show what an
`AssertionError` looks like for a broken claim. Explain in a comment why `assert` must not be used for user input validation.

### EXC-I11 · Using else

Write a retry loop that tries up to 3 times to "read" a lab result from a function that fails twice (use an iterator of
outcomes). Use `try/except/else` with `break` in `else`, and `for/else` to report total failure.

### EXC-I12 · Handling multiple exceptions

Write `charge_for(encounter_id)` that can fail with: unknown encounter (`LookupError`), missing charge (`ValueError`). Call
it for 1001, 1010 and 9999 and handle each case differently.

### EXC-I13 · Traceback

Capture a full traceback as a string with `traceback.format_exc()` inside an `except` and print only its last line.

### EXC-I14 · Raising exceptions

Write `transfer(patient_id, from_ward, to_ward, wards)` that validates inputs and raises the most appropriate built-in
exception: `KeyError` unknown ward, `ValueError` patient not in from_ward, `RuntimeError` destination full (cap 2).

### EXC-I15 · Using finally

Simulate acquiring and releasing a bed lock: `acquire()` prints `locked`, the work may fail, and `release()` must always
run in `finally`. Run one success and one failure.

## Advanced

### EXC-A01 · Context managers

Write a context manager class `Transaction` for a dict-based "database": on enter it snapshots the data, on exit with an
exception it restores the snapshot and suppresses nothing. Show a successful update and a rolled-back one.

### EXC-A02 · Exception groups

Validate many claims at once and raise all problems together with `ExceptionGroup`. Handle them with `except*` separately
for `ValueError` and `KeyError` (Python 3.11+).

### EXC-A03 · Custom exceptions

Design an error-code system: `AmeriMedError` base with class attributes `code` and `http_status`, subclasses
`NotFound(404)`, `Conflict(409)`, `ValidationFailed(422)`. Write `to_response(exc)` that turns any exception into a dict
(unknown exceptions -> 500 without leaking the message).

### EXC-A04 · Context managers

Use `contextlib.suppress`, `contextlib.contextmanager` and `ExitStack`: (a) delete a temp file that may not exist,
(b) a `timer(label)` context manager, (c) open three report files at once with ExitStack and write to all.

### EXC-A05 · Exception chaining

Show implicit chaining (`__context__`, "During handling of the above exception...") vs explicit (`from e`, `__cause__`) vs
suppressed (`from None`). Print the three attributes for each case.

### EXC-A06 · Retry decorator

Write a decorator `retry(times, exceptions, backoff)` that retries a function on the listed exceptions, recording the
(simulated) waits without sleeping, and re-raises the last error when out of attempts. Test with a flaky payer API.

### EXC-A07 · Exceptions vs return codes

Compare EAFP ("easier to ask forgiveness") and LBYL ("look before you leap") for reading nested optional fields from 1,000
records where 10% are missing data. Implement both and time them; explain when each is preferable.

### EXC-A08 · Logging exceptions

Use the `logging` module to log an exception with its traceback (`logger.exception`) into a `StringIO` stream, then print the
first and last lines of the captured log.

### EXC-A09 · Custom exceptions

Make a custom exception copyable/picklable: `ClaimError(claim_id, reason)` must survive `copy.deepcopy` (which uses the same
`__reduce__` mechanism as `pickle`, e.g. when errors cross process boundaries) with its attributes intact. Pass all
constructor args to `super().__init__`. Show the bug when you don't.

### EXC-A10 · Validation framework

Build a small validator that collects ALL errors for a patient record instead of stopping at the first: each rule is a
function raising `ValueError`; `validate(record, rules)` returns a list of messages. Rules: name has two parts, dob is a
valid past date, state is 2 upper-case letters, email contains `@` if present.

### EXC-A11 · warnings

Use the `warnings` module to issue a `DeprecationWarning` from an old function `get_pt(pid)` that forwards to
`get_patient(pid)`. Capture warnings with `warnings.catch_warnings(record=True)` and print the message and category.

### EXC-A12 · Clean-up

Explain resource clean-up order: nested `try/finally` blocks and a `with` inside a loop that raises on the 2nd item. Print
the sequence of enter/exit/finally messages and confirm all resources were released.

### EXC-A13 · Exception performance

Show that raising exceptions in a hot loop is slow: time converting 10,000 values where 50% are invalid, using
`try/except` vs pre-checking with `str.isdigit()`. Print the ratio rounded to 1 decimal (it varies) and conclude.

### EXC-A14 · Batch processing

Process all ENCOUNTERS into invoices where any row can fail (missing charge, unknown patient, missing claim). Use a
"dead-letter" list: failures are stored with the encounter id, exception type and message; successes continue. At the end
print the success count, the dead letters, and raise a summary `RuntimeError` only if more than 30% failed.

### EXC-A15 · sys.excepthook

Install a custom `sys.excepthook` that prints a one-line friendly message for uncaught `AmeriMedError`s and delegates other
errors to the default hook. Demonstrate by calling the hook directly with an exception (don't crash the run). Restore it.
