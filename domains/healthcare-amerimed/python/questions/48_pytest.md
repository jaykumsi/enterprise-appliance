# 48 · pytest

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/pytest](https://github.com/tinitiateprime/python/tree/main/python-libraries/pytest)

Subtopics: writing test functions with plain `assert`, running pytest, testing exceptions, skipping and xfail, fixtures (including tmp_path, monkeypatch, capsys, caplog), parametrize, marks, conftest.py, mocking APIs and databases, and test organisation. Install: `pip install pytest`.

Each answer writes test files and runs `python -m pytest` on them with the helper `run_pytest(files, *args)` (shown in the instructor helpers), printing pytest's summary line.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install pytest`

## Beginner

### PYT-B01 · First test

Write `calculator.py` with `copay(charge, rate=0.2)` and `test_calculator.py` with a test function using plain `assert`. Run pytest.

### PYT-B02 · Multiple tests

Add three more tests for `copay` (custom rate, zero charge, rounding) in the same file and run them.

### PYT-B03 · A failing test

Write a test that fails and show pytest's summary (`1 failed`). Use `-x` to stop at the first failure.

### PYT-B04 · Testing exceptions

Use `pytest.raises(ValueError)` to test that `parse_age("abc")` raises, and `match=` to check the message.

### PYT-B05 · Testing with data

Copy `amerimed.py` next to the tests and write tests that check facts about the practice data (8 patients, every claim id starts with `C-`).

### PYT-B06 · Skipping

Skip one test with `@pytest.mark.skip(reason=...)` and another with `pytest.mark.skipif(sys.platform == "nonexistent", ...)`. Run with `-rs` to see skip
reasons.

### PYT-B07 · xfail

Mark a test for a known bug with `@pytest.mark.xfail(reason=...)` and show it is reported as `xfailed`.

### PYT-B08 · Approximate comparisons

Use `pytest.approx` to compare floats (`0.1 + 0.2 == pytest.approx(0.3)`) and a list of averages.

### PYT-B09 · Test classes

Group related tests in a class `TestWard` (no base class needed) and run them.

### PYT-B10 · Selecting tests

Run only tests whose name matches an expression with `-k "copay and not zero"`.

### PYT-B11 · Verbose output

Run tests with `-v` and print the PASSED lines (not just the summary). Use a subprocess directly to see all lines.

### PYT-B12 · Assertion introspection

Show pytest's detailed assertion message for comparing two dicts that differ in one key (print the lines starting with `E`).

### PYT-B13 · Testing a module

Write `products.py` (drug formulary: `price(drug)` raising KeyError for unknown drugs) and tests for a known drug, an unknown drug and the price type.

### PYT-B14 · Test discovery rules

Show pytest's discovery: files `test_*.py` or `*_test.py`, functions `test_*`, classes `Test*`. Create files that do and don't match and count
collected tests with `--collect-only -q`.

### PYT-B15 · Exit codes

Run pytest in a subprocess and print the exit code for an all-passing run (0) and a run with a failure (1); CI systems rely on these.

## Intermediate

### PYT-I01 · Fixtures

Write a fixture `patients` that returns a fresh deep copy of PATIENTS, and two tests that use it (one mutates it) to show isolation.

### PYT-I02 · Parametrize

Use `@pytest.mark.parametrize` to test BMI categories for 5 input rows in one test function (each row becomes its own test).

### PYT-I03 · tmp_path

Use the built-in `tmp_path` fixture to test a function that writes a census CSV and reads it back.

### PYT-I04 · monkeypatch

Use `monkeypatch.setenv` to test a function that reads `AMERIMED_ENV`, and `monkeypatch.setattr` to replace a function returning today's date.

### PYT-I05 · capsys

Use `capsys` to capture printed output from a report function and assert on it.

### PYT-I06 · caplog

Use `caplog` to assert that a WARNING is logged for denied claims.

### PYT-I07 · conftest.py

Put shared fixtures (`claims`, `paid_claims`) in `conftest.py` so tests in two different files can use them without importing.

### PYT-I08 · Fixture scopes and teardown

Use a `scope="module"` fixture with `yield` for setup/teardown (an in-memory SQLite DB); count setups with a module-level list to show it ran once for
3 tests.

### PYT-I09 · Parametrized fixtures

Parametrize a fixture over payers (`params=["Medicare", "Aetna", "Cigna"]`) so every test using it runs once per payer.

### PYT-I10 · Custom marks

Register custom marks (`slow`, `db`) in `pytest.ini`, mark tests and run only non-slow tests with `-m "not slow"`.

### PYT-I11 · Mocking an API

Test `get_patient_name(pid)` that calls `requests.get` by monkeypatching `requests.get` with a fake that returns an object with `.json()` and
`.status_code`.

### PYT-I12 · Testing database insertion

Test a `db_insertion.py` module that inserts patients into SQLite: use a fixture that creates the schema in a `tmp_path` database file, insert rows,
and assert counts and uniqueness errors.

### PYT-I13 · parametrize with ids

Parametrize claim-routing tests with readable `ids=` and with `pytest.param(..., marks=pytest.mark.xfail)` for a known-wrong case.

### PYT-I14 · Testing warnings

Use `pytest.warns(DeprecationWarning)` to check that an old function warns.

### PYT-I15 · Fixture factories

Write a factory fixture `make_claim(**overrides)` that builds valid claim dicts with sensible defaults, and use it in several tests.

## Advanced

### PYT-A01 · Testing an API with a local server

Write a fixture that starts a tiny local HTTP server (http.server in a thread) serving patient JSON, yields its base URL and shuts it down; test a real
`requests`-based client against it.

### PYT-A02 · Property-based style

Write a parametrized test over 200 seeded random claims checking invariants of `apply_payment` (no external libraries): generate cases in a helper and
use `pytest.mark.parametrize` with the generated list.

### PYT-A03 · Fixtures with request and finalizers

Write a fixture that reads a marker argument (`@pytest.mark.ward("ICU")`) via `request.node.get_closest_marker` to configure the object it returns,
with a default when the marker is absent.

### PYT-A04 · Snapshot testing

Implement a simple snapshot fixture: on first run it writes the output of a report function to `snapshots/<test>.txt`; later runs compare against it.
Run twice (second run passes), then change the report and show it fails.

### PYT-A05 · Testing async code

Test coroutines without plugins by running them with `asyncio.run` inside regular tests, including a timeout case. (With the pytest-asyncio plugin you
would mark tests `@pytest.mark.asyncio`.)

### PYT-A06 · Coverage of branches

Use pytest's `--durations` and the standard-library `trace` module idea: write tests for a triage function and use `-q --durations=2` to show slowest
tests; explain in a comment how you'd add `pytest-cov` (`pytest --cov=triage --cov-report=term-missing`).

### PYT-A07 · Testing with fakes vs mocks

Test a `DischargeService` twice: with `unittest.mock.Mock` (verifying calls) and with a hand-written in-memory fake repository (verifying resulting
state). Explain which is less brittle in a comment.

### PYT-A08 · Hooks in conftest

Add a `pytest_collection_modifyitems` hook in conftest.py that automatically marks tests whose name contains `slow` with `@pytest.mark.slow`, then
deselect them with `-m "not slow"`.

### PYT-A09 · Testing CLI with subprocess

Write a CLI script `census.py` (prints the number of patients in a state given as argument) and test it end to end with `subprocess.run` inside pytest,
checking stdout and the exit code for good and bad arguments.

### PYT-A10 · Data-driven tests from files

Load test cases from a JSON file (`cases/triage_cases.json`) in a `pytest_generate_tests` hook so non-programmers can add cases without editing code.

### PYT-A11 · Testing time

Freeze time for a test without plugins: inject a clock into the code under test and provide a `fixed_clock` fixture; test an "overdue encounter" rule at
several fixed dates using parametrize.

### PYT-A12 · Organising a test suite

Create a small project layout (`src/amerimed_tools/`, `tests/unit/`, `tests/integration/`), configure `pyproject.toml` with `[tool.pytest.ini_options]`
(`testpaths`, `pythonpath`, markers) and run the whole suite, then only unit tests.

### PYT-A13 · Flaky test detection

A test that uses random data without a seed can pass or fail from run to run (flaky). Make it reproducible by seeding the random generator from an
environment variable (`TEST_SEED`), then run the suite 3 times with the same seed and show the outcomes are identical.

### PYT-A14 · Contract tests for two implementations

Run the same test suite against two implementations of a `PatientStore` interface (in-memory dict and SQLite) using a parametrized fixture with
`params=["memory", "sqlite"]`, so both must behave identically.

### PYT-A15 · Testing pandas code

Test a pandas transformation (`claims_summary(df)` grouping by payer) with `pandas.testing.assert_frame_equal`, including dtype and index checks.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### PYT-E01 · Fixtures (scopes, factories and teardown order)

Write a `conftest.py` with: a **session**-scoped `db` fixture that creates an in-memory-like SQLite file, loads
ENCOUNTERS once and closes it at the end; a **function**-scoped `tx` fixture that wraps each test in a transaction and
rolls it back (so tests can write without affecting each other); and a **factory** fixture `make_claim(**overrides)`.
Write tests that insert rows through `tx` and prove the next test still sees the original 10 encounters. Record the
setup/teardown order in a log file and check it.

Acceptance checks:

```python
from pathlib import Path
code, summary, _ = run_fixture_suite()
assert code == 0 and summary == "4 passed"
assert Path("fixture_log.txt").read_text().split() == ["db-setup", "tx-begin", "tx-rollback", "tx-begin", "tx-rollback",
                                                      "tx-begin", "tx-rollback", "tx-begin", "tx-rollback", "db-teardown"]
```

### PYT-E02 · Parametrize (ids, indirect parametrization and generated cases)

Test a `bp_category(systolic, diastolic)` function with `pytest.mark.parametrize` using: readable `ids=` for each
case, `pytest.param(..., marks=pytest.mark.xfail(reason=...))` for a known-wrong boundary, **stacked** parametrize
decorators to test every combination of two lists, and `pytest_generate_tests` in `conftest.py` that generates one test
per VITALS row (id = `"<patient_id>-<date>"`). Check the collected test ids with `--collect-only -q`.

Acceptance checks:

```python
code, summary, out = run_param_suite()
assert code == 0 and summary == "16 passed, 1 xfailed"
assert "test_table[stage2-diastolic]" in out and "test_vitals_row[106-2024-03-01]" in out
```

### PYT-E03 · monkeypatch, capsys and caplog (testing code with side effects)

`daily_report()` reads `AMERIMED_ENV` from the environment, gets today's date from `datetime.date.today()`, prints a
summary, logs a warning when there are open encounters, and writes `report_<date>.txt` into the current folder. Test it
**without** touching the real environment, clock or folder: `monkeypatch.setenv`, `monkeypatch.chdir(tmp_path)`,
monkeypatching the module's `date` with a fake class, `capsys.readouterr()` for stdout and `caplog` for the warning.

Acceptance checks:

```python
from pathlib import Path
code, summary, _ = run_side_effect_suite()
assert code == 0 and summary == "3 passed"
assert not list(Path(".").glob("report_*.txt"))       # nothing written outside tmp_path
```

### PYT-E04 · Marks and conftest.py (custom marks, options and selection)

Add a custom `--run-slow` command-line option in `conftest.py` (`pytest_addoption`) so tests marked
`@pytest.mark.slow` are **skipped by default** (`pytest_collection_modifyitems`), register the `slow` and `db` markers
in `pytest.ini` with `--strict-markers` (a typo in a marker must fail), and select tests with `-m "db and not slow"`.
Report the summaries of four runs.

Acceptance checks:

```python
r = run_mark_suite()
assert r["default"] == "2 passed, 1 skipped"
assert r["run_slow"] == "3 passed"
assert r["db_not_slow"] == "1 passed, 2 deselected"
assert r["typo"][0] != 0 and "'sloww' not found" in r["typo"][1]
```

### PYT-E05 · Mocking APIs (pytest-style mocks and coverage of error paths)

`ClaimSubmitter.submit(claim)` posts to a payer API with `requests.post`, returns the payer's claim number, raises
`PayerRejected` on HTTP 4xx (with the payer's message) and retries **once** on `requests.Timeout`. Write pytest tests
that monkeypatch `requests.post` with small fake functions (no network, no extra libraries), covering: success,
4xx rejection message, one timeout then success, two timeouts (raises), and assert the exact JSON payload sent. Use
`pytest.raises(..., match=...)`.

Acceptance checks:

```python
code, summary, _ = run_api_suite()
assert code == 0 and summary == "5 passed"
```
