# 47 · unittest (Unit Testing)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/unittest](https://github.com/tinitiateprime/python/tree/main/python-libraries/unittest)

Subtopics: writing TestCase classes, assertions, setUp/tearDown, running tests programmatically, test discovery in a `tests/` package, skipping, subTest, testing exceptions, mocking with `unittest.mock`.

Answers run tests programmatically with the helper `run_tests(*cases)` (shown in the instructor helpers) and print a short summary. In your project you would run `python -m unittest -v`.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### UT-B01 · First test case

Write a function `bmi(kg, m)` and a `TestCase` with one test `test_normal_bmi` using `assertEqual`. Run it.

### UT-B02 · Multiple assertions

Test a `copay(charge, rate)` function with `assertEqual`, `assertAlmostEqual` (floats) and `assertGreater`.

### UT-B03 · Boolean and membership assertions

Test `is_fever(temp)` with `assertTrue`/`assertFalse`, and that `"Warfarin"` is in the drug list with `assertIn`.

### UT-B04 · A failing test

Write a test that fails (expecting the wrong BMI) and show the failure count; then print the assertion message from the result.

### UT-B05 · Testing exceptions

Test that `parse_age("abc")` raises `ValueError` using `assertRaises` as a context manager.

### UT-B06 · setUp

Use `setUp` to build a fresh list of patients for every test so one test's changes don't affect another. Two tests modify the list.

### UT-B07 · tearDown

Create a temp file in `setUp` and delete it in `tearDown`; test that the file contains the expected census line.

### UT-B08 · assertIsNone / assertIsNotNone

Test `find_patient(pid)` returns None for 999 and a dict for 101.

### UT-B09 · Comparing collections

Use `assertListEqual`, `assertDictEqual` and `assertCountEqual` (same items, any order) to test functions returning lists/dicts.

### UT-B10 · Skipping tests

Skip one test unconditionally (`@unittest.skip`) and another conditionally (`@unittest.skipIf(sys.platform == "nonexistent", ...)`). Show the skipped
count.

### UT-B11 · Test naming

Show that only methods starting with `test` are run: add a helper method `check_range` and a test method that uses it.

### UT-B12 · Custom failure messages

Add a custom `msg=` to an assertion so the failure explains which claim was wrong. Make it fail on purpose and print the message.

### UT-B13 · assertRaises with message

Use `assertRaisesRegex` to check both the exception type and that its message mentions the bad value.

### UT-B14 · Testing a class

Test a `Ward` class (admit, discharge, is_full) with three test methods.

### UT-B15 · Running from the command line

Write a test module file `test_bmi.py` with an `if __name__ == "__main__": unittest.main()` block and run it with `python -m unittest` via
`subprocess`. Print the last line of the output.

## Intermediate

### UT-I01 · subTest

Use `self.subTest` to check BMI categories for several input rows in one test, so each failing row is reported separately.

### UT-I02 · setUpClass

Use `setUpClass` to load expensive shared data once (build a claims index) and count how many times it ran across 3 tests.

### UT-I03 · Mocking a function

`get_eligibility(member_id)` calls a slow external API function `call_payer_api`. Test it with `unittest.mock.patch` replacing the API with a fake that
returns a canned response, and assert it was called with the right argument.

### UT-I04 · Mocking side effects

Use `Mock(side_effect=...)` to simulate an API that fails with `ConnectionError` twice then succeeds, and test a retry function.

### UT-I05 · Patching time

Test `is_overdue(encounter)` that compares against today's date by patching a `today()` function to return a fixed date.

### UT-I06 · Test discovery

Create a `tests/` package with two test modules and discover/run them with `unittest.TestLoader().discover("tests")`.

### UT-I07 · expectedFailure

Mark a test for a known bug with `@unittest.expectedFailure` and show it counts as an expected failure, not a failure.

### UT-I08 · Testing output

Test a function that prints a report by capturing stdout with `contextlib.redirect_stdout` and asserting on the text.

### UT-I09 · Testing logs

Use `assertLogs` to check that `process_claim` logs a WARNING for Denied claims and `assertNoLogs` (3.10+) for Paid claims.

### UT-I10 · Mocking file I/O

Test `load_census(path)` without real files using `mock.patch("builtins.open", mock_open(read_data=...))`.

### UT-I11 · Testing with temp directories

Use `tempfile.TemporaryDirectory` in setUp/tearDown (or `addCleanup`) to test a function that writes daily report files into a folder.

### UT-I12 · Floating point assertions

Test money calculations with `assertAlmostEqual(places=2)` and show why `assertEqual(0.1 + 0.2, 0.3)` fails.

### UT-I13 · MagicMock objects

Test a `notify_patient(patient, sender)` function by passing a `MagicMock` sender, then inspect `call_args` to check the message content.

### UT-I14 · Programmatic suites

Build a `unittest.TestSuite` with only selected tests by name (`TestClass("test_name")`) and run it.

### UT-I15 · Testing generators and iterators

Test a generator `batches(items, n)` produces the right chunks, handles an empty input and doesn't consume the input eagerly (use `itertools.count`
with `islice`).

## Advanced

### UT-A01 · Test fixtures across modules

Use module-level `setUpModule`/`tearDownModule` (simulate by a module file) to create an in-memory SQLite database once for all tests in a module, and
run the module's tests.

### UT-A02 · Testing a repository with a fake

Define a repository interface (`get`, `save`), a real implementation over a dict and a FakeRepository for tests. Test a `DischargeService` that uses
the repository, asserting on the saved state, without touching real storage.

### UT-A03 · Parameterised test classes

Generate test methods dynamically for every row of a CSV-like test table (`load_ndc_cases`) by adding methods to a TestCase class with `setattr`, so
each case appears as its own test.

### UT-A04 · Mocking with autospec

Show why `autospec=True` matters: a plain Mock accepts a wrong call signature silently, while `create_autospec` raises `TypeError`, catching bugs
where the code calls the dependency incorrectly.

### UT-A05 · Testing exceptions in detail

Use `assertRaises` as a context manager to capture the exception object and assert on its attributes (a custom `ClaimError` with `code` and
`claim_id`).

### UT-A06 · Custom assertions

Create a mixin with domain-specific assertions (`assertValidClaim`, `assertBalanced(claims)`) producing clear messages, and use it in two test classes.

### UT-A07 · Testing time-dependent code

Refactor a function that calls `datetime.now()` internally into one that receives a clock, and test business-hours logic at several fixed times
(including weekend and boundary minutes).

### UT-A08 · Coverage

Measure which lines of a small function are executed by tests using the standard library `trace` module (count line hits), showing an untested branch.
(Real projects use the `coverage` package: `coverage run -m unittest`.)

### UT-A09 · Testing async code

Test coroutines with `unittest.IsolatedAsyncioTestCase` (async test methods, `asyncSetUp`) for an async eligibility checker using an `AsyncMock`.

### UT-A10 · Golden master testing

Protect a report generator against unintended changes with a golden-file test: write the expected output once (`expected_report.txt`), then compare the
current output in a test; show the diff (`difflib.unified_diff`) when it changes.

### UT-A11 · Property-style tests

Without extra libraries, write a property-style test that generates 500 random claims (seeded) and checks invariants of `apply_payment` (paid never
exceeds billed, status Paid iff fully paid), reporting the first failing example.

### UT-A12 · Testing CLI programs

Test a `main(argv)` CLI function end to end: check the exit code and the captured stdout/stderr for valid input, missing arguments and an unknown
patient.

### UT-A13 · Test doubles overview

Demonstrate the four kinds of test doubles for an `AppointmentService` that depends on a calendar and a notifier: a dummy (unused arg), a stub (canned
answer), a spy/mock (records calls) and a fake (working in-memory implementation). One test each.

### UT-A14 · Test isolation problems

Show a test-order dependency bug: two tests share a module-level list that the first test mutates. Run them in two different orders (custom suite order)
to reveal the problem, then fix it with setUp.

### UT-A15 · Testing database code

Test a small data-access layer against an in-memory SQLite database created fresh in `setUp`: insert claims, test a `denial_rate(payer)` query and
transaction rollback on error.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### UT-E01 · Writing TestCase classes (a full suite for a billing module)

Write a module `billing.py` (create it from your answer) with `patient_share(claim)` and `collection_rate(claims)`,
and a `unittest` suite that covers: normal values, a Denied claim, paid > billed (must raise `ValueError`), an empty
list (rate 0.0), rounding to cents, and **every** CLAIMS row via `subTest` with the claim id in the failure message.
Use `setUpClass` for shared data and `assertAlmostEqual(places=2)` for money. Run the suite programmatically and return
`(tests_run, failures, errors)`. Then break `billing.py` on purpose and show the suite catches it.

Acceptance checks:

```python
assert run_suite() == (6, 0, 0)
break_billing()
run, failures, errors = run_suite()
assert run == 6 and failures + errors >= 2
```

### UT-E02 · Mocking with unittest.mock (patch, side_effect and call assertions)

`notify_denials(claims, sender)` emails the billing team about every Denied claim through
`sender.send(to, subject, body)`, retries once on `ConnectionError`, and logs (via `logging`) any claim it could not
report. Test it with `unittest.mock`: a `Mock(spec=...)` sender so misspelt methods fail, `side_effect` lists to
simulate one transient failure and one permanent failure, `assert_has_calls` with exact arguments, and
`self.assertLogs` to check the error log. Also patch `time.sleep` so the retry does not slow the test.

Acceptance checks:

```python
result = run_mock_tests()
assert result.testsRun == 3 and result.wasSuccessful()
```

### UT-E03 · Test discovery (a tests/ package with fixtures files and skips)

Create a small project: `amerimed_tools/` (package with `vitals.py` containing `bp_category(s, d)`) and a `tests/`
package with two test modules, a `tests/data/vitals_cases.csv` file of `(systolic, diastolic, expected)` cases loaded
relative to the test file (`Path(__file__).parent`), one test **skipped** when `pandas` is missing
(`@unittest.skipUnless`), and one `expectedFailure` documenting a known bug. Run discovery with
`python -m unittest discover -s tests -t .` in a subprocess and parse the summary line.

Acceptance checks:

```python
summary = discover()
assert summary["ran"] == 4 and summary["ok"] and summary["expected_failures"] == 1
```

### UT-E04 · setUp/tearDown (isolating tests that touch files and globals)

`archive_old_exports(folder, today)` moves CSV exports older than 30 days into `folder/archive/` and updates a
module-level counter `ARCHIVED`. Write tests that never touch real folders or leak state: a `tempfile.TemporaryDirectory`
created in `setUp` and removed with `addCleanup`, a fixed `today` (no real clock), file modification times set with
`os.utime`, and `mock.patch.object` to reset `ARCHIVED` for each test. Prove isolation by running the suite twice in a
row with the same results, and that no temp folder is left behind.

Acceptance checks:

```python
first, second, leftovers = run_twice()
assert first == second == (3, 0, 0) and leftovers == []
```

### UT-E05 · Testing exceptions and edge cases (property-style tests without libraries)

Write a randomised "property" test for `split_payment(total_cents, parts)` (splits a bill into `parts` shares that
differ by at most 1 cent and add up exactly to the total) **without** third-party libraries: generate 2,000 random
inputs with a seeded `random.Random`, check the three properties for each, and when a property fails, **shrink** the
failing input (halve and decrement, then search small values exhaustively, because greedy shrinking can get
stuck) and report the smallest counterexample. Show it catches a buggy version
that uses `round(total / parts)`.

Acceptance checks:

```python
assert check(split_payment) is None
bad = check(buggy_split)
assert bad is not None and bad["total"] <= 10 and bad["parts"] <= 10
```
