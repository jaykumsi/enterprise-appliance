# 48 · pytest — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/48_pytest.md) · Source: [48_pytest.py](48_pytest.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
def run_pytest(files, *args):
    """Write {path: source} files and run pytest on them in a subprocess; return pytest's final summary line."""
    import os
    import subprocess
    from pathlib import Path
    for path, text in files.items():
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(text)
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([os.getcwd(), os.environ.get("PYTHONPATH", "")]),
           "PYTHONDONTWRITEBYTECODE": "1"}
    out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--color=no", *args],
                         capture_output=True, text=True, env=env)
    import re
    lines = [l for l in out.stdout.splitlines() if l.strip()]
    return re.sub(r" in [\d.]+s.*$", "", lines[-1].strip("= ")) if lines else out.stderr.strip()


AMERIMED_SRC = open(__file__.rsplit("solutions", 1)[0] + "amerimed.py", encoding="utf-8").read()


def _pytest(*args):
    """Helper used by the Expert answers: run pytest in a subprocess and return (exit_code, last summary line)."""
    import re
    import subprocess
    import sys
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *args],
                       capture_output=True, text=True)
    lines = [l for l in r.stdout.strip().splitlines() if l.strip()]
    summary = re.sub(r" in [\d.]+s.*$", "", lines[-1].strip("= ")) if lines else ""
    return r.returncode, summary, r.stdout
```

## Beginner

### PYT-B01 · First test

Write `calculator.py` with `copay(charge, rate=0.2)` and `test_calculator.py` with a test function using plain `assert`. Run pytest.

```python
print(run_pytest({
    "calculator.py": "def copay(charge, rate=0.2):\n    return round(charge * rate, 2)\n",
    "test_calculator.py": "from calculator import copay\n\ndef test_copay():\n    assert copay(180) == 36.0\n",
}))
```

Output:

```text
1 passed
```

### PYT-B02 · Multiple tests

Add three more tests for `copay` (custom rate, zero charge, rounding) in the same file and run them.

```python
print(run_pytest({
    "calculator.py": "def copay(charge, rate=0.2):\n    return round(charge * rate, 2)\n",
    "test_calculator.py": ("from calculator import copay\n\n"
                           "def test_default():\n    assert copay(180) == 36.0\n\n"
                           "def test_rate():\n    assert copay(5400, 0.1) == 540.0\n\n"
                           "def test_zero():\n    assert copay(0) == 0\n\n"
                           "def test_rounding():\n    assert copay(1250.5, 0.0825) == 103.17\n"),
}))
```

Output:

```text
4 passed
```

### PYT-B03 · A failing test

Write a test that fails and show pytest's summary (`1 failed`). Use `-x` to stop at the first failure.

```python
print(run_pytest({"test_fail.py": "def test_bmi():\n    assert round(82 / 1.78 ** 2, 1) == 30.0\n\n"
                                  "def test_never_runs_with_x():\n    assert True\n"}, "-x"))
```

Output:

```text
1 failed
```

### PYT-B04 · Testing exceptions

Use `pytest.raises(ValueError)` to test that `parse_age("abc")` raises, and `match=` to check the message.

```python
print(run_pytest({"test_parse.py": ("import pytest\n\ndef parse_age(text):\n    if not text.isdigit():\n"
                                    "        raise ValueError(f'invalid age: {text!r}')\n    return int(text)\n\n"
                                    "def test_bad_age():\n    with pytest.raises(ValueError, match='invalid age'):\n"
                                    "        parse_age('abc')\n\ndef test_good_age():\n    assert parse_age('40') == 40\n")}))
```

Output:

```text
2 passed
```

### PYT-B05 · Testing with data

Copy `amerimed.py` next to the tests and write tests that check facts about the practice data (8 patients, every claim id starts with `C-`).

```python
print(run_pytest({"amerimed.py": AMERIMED_SRC,
                  "test_data.py": ("from amerimed import PATIENTS, CLAIMS\n\ndef test_patient_count():\n    assert len(PATIENTS) == 8\n\n"
                                   "def test_claim_ids():\n    assert all(c['claim_id'].startswith('C-') for c in CLAIMS)\n")}))
```

Output:

```text
2 passed
```

### PYT-B06 · Skipping

Skip one test with `@pytest.mark.skip(reason=...)` and another with `pytest.mark.skipif(sys.platform == "nonexistent", ...)`. Run with `-rs` to see skip
reasons.

```python
print(run_pytest({"test_skip.py": ("import sys\nimport pytest\n\n@pytest.mark.skip(reason='lab interface not available')\n"
                                   "def test_lab():\n    assert False\n\n"
                                   "@pytest.mark.skipif(sys.platform == 'nonexistent', reason='platform')\ndef test_runs():\n    assert True\n")},
                 "-rs"))
```

Output:

```text
1 passed, 1 skipped
```

### PYT-B07 · xfail

Mark a test for a known bug with `@pytest.mark.xfail(reason=...)` and show it is reported as `xfailed`.

```python
print(run_pytest({"test_xfail.py": ("import pytest\n\ndef age(dob_year, year=2024):\n    return year - dob_year\n\n"
                                    "@pytest.mark.xfail(reason='ignores whether the birthday has passed')\n"
                                    "def test_age_before_birthday():\n    assert age(1984) == 39\n")}))
```

Output:

```text
1 xfailed
```

### PYT-B08 · Approximate comparisons

Use `pytest.approx` to compare floats (`0.1 + 0.2 == pytest.approx(0.3)`) and a list of averages.

```python
print(run_pytest({"test_approx.py": ("import pytest\n\ndef test_float():\n    assert 0.1 + 0.2 == pytest.approx(0.3)\n\n"
                                     "def test_list():\n    assert [98.6 / 3, 101.3 / 3] == pytest.approx([32.87, 33.77], abs=0.01)\n")}))
```

Output:

```text
2 passed
```

### PYT-B09 · Test classes

Group related tests in a class `TestWard` (no base class needed) and run them.

```python
print(run_pytest({"test_ward.py": ("class Ward:\n    def __init__(self, cap):\n        self.cap, self.patients = cap, []\n"
                                   "    def admit(self, pid):\n        if len(self.patients) >= self.cap:\n            raise RuntimeError('full')\n"
                                   "        self.patients.append(pid)\n\n"
                                   "class TestWard:\n    def test_admit(self):\n        w = Ward(1)\n        w.admit(101)\n"
                                   "        assert w.patients == [101]\n\n    def test_full(self):\n        import pytest\n"
                                   "        w = Ward(0)\n        with pytest.raises(RuntimeError):\n            w.admit(101)\n")}))
```

Output:

```text
2 passed
```

### PYT-B10 · Selecting tests

Run only tests whose name matches an expression with `-k "copay and not zero"`.

```python
print(run_pytest({"test_select.py": ("def test_copay_default():\n    assert True\n\ndef test_copay_zero():\n    assert True\n\n"
                                     "def test_bmi():\n    assert True\n")}, "-k", "copay and not zero"))
```

Output:

```text
1 passed, 2 deselected
```

### PYT-B11 · Verbose output

Run tests with `-v` and print the PASSED lines (not just the summary). Use a subprocess directly to see all lines.

```python
import sys
import os
import subprocess
open("test_v.py", "w").write("def test_a():\n    assert 1\n\ndef test_b():\n    assert 2\n")
out = subprocess.run([sys.executable, "-m", "pytest", "-v", "-p", "no:cacheprovider", "--color=no", "test_v.py"],
                     capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
print([l.split(" ")[0] + " " + l.split(" ")[1] for l in out.stdout.splitlines() if "PASSED" in l])
```

Output:

```text
['test_v.py::test_a PASSED', 'test_v.py::test_b PASSED']
```

### PYT-B12 · Assertion introspection

Show pytest's detailed assertion message for comparing two dicts that differ in one key (print the lines starting with `E`).

```python
import sys
import os
import subprocess
open("test_diff.py", "w").write("def test_claim():\n    expected = {'claim_id': 'C-5001', 'status': 'Paid', 'paid': 144.0}\n"
                                "    actual = {'claim_id': 'C-5001', 'status': 'Denied', 'paid': 144.0}\n    assert actual == expected\n")
out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--color=no", "test_diff.py"],
                     capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
print([l for l in out.stdout.splitlines() if l.startswith("E ")][:4])
```

Output:

```text
["E       AssertionError: assert {'claim_id': ...'paid': 144.0} == {'claim_id': ...'paid': 144.0}", 'E         ', 'E         Omitting 2 identical items, use -vv to show', 'E         Differing items:']
```

### PYT-B13 · Testing a module

Write `products.py` (drug formulary: `price(drug)` raising KeyError for unknown drugs) and tests for a known drug, an unknown drug and the price type.

```python
print(run_pytest({"products.py": "PRICES = {'Metformin': 4.0, 'Lisinopril': 3.5, 'Warfarin': 6.25}\n\ndef price(drug):\n    return PRICES[drug]\n",
                  "test_products.py": ("import pytest\nfrom products import price\n\ndef test_known():\n    assert price('Warfarin') == 6.25\n\n"
                                       "def test_unknown():\n    with pytest.raises(KeyError):\n        price('Aspirin')\n\n"
                                       "def test_type():\n    assert isinstance(price('Metformin'), float)\n")}))
```

Output:

```text
3 passed
```

### PYT-B14 · Test discovery rules

Show pytest's discovery: files `test_*.py` or `*_test.py`, functions `test_*`, classes `Test*`. Create files that do and don't match and count
collected tests with `--collect-only -q`.

```python
import sys
import os
import subprocess
files = {"test_a.py": "def test_one():\n    pass\n", "b_test.py": "def test_two():\n    pass\n",
         "helpers.py": "def test_not_collected():\n    pass\n", "test_c.py": "def check_three():\n    pass\nclass TestX:\n    def test_four(self):\n        pass\n"}
for p, t in files.items():
    open(p, "w").write(t)
out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"], capture_output=True, text=True,
                     env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
print(sorted(l for l in out.stdout.splitlines() if "::" in l))
```

Output:

```text
['b_test.py::test_two', 'test_a.py::test_one', 'test_c.py::TestX::test_four']
```

### PYT-B15 · Exit codes

Run pytest in a subprocess and print the exit code for an all-passing run (0) and a run with a failure (1); CI systems rely on these.

```python
import sys
import os
import subprocess
env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
open("test_ok.py", "w").write("def test_ok():\n    assert True\n")
open("test_bad.py", "w").write("def test_bad():\n    assert False\n")
codes = [subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f], capture_output=True, env=env).returncode
         for f in ("test_ok.py", "test_bad.py")]
print(codes)
```

Output:

```text
[0, 1]
```

## Intermediate

### PYT-I01 · Fixtures

Write a fixture `patients` that returns a fresh deep copy of PATIENTS, and two tests that use it (one mutates it) to show isolation.

```python
print(run_pytest({"amerimed.py": AMERIMED_SRC,
                  "test_fixture.py": ("import copy\nimport pytest\nfrom amerimed import PATIENTS\n\n@pytest.fixture\n"
                                      "def patients():\n    return copy.deepcopy(PATIENTS)\n\n"
                                      "def test_remove(patients):\n    patients.pop()\n    assert len(patients) == 7\n\n"
                                      "def test_untouched(patients):\n    assert len(patients) == 8\n")}))
```

Output:

```text
2 passed
```

### PYT-I02 · Parametrize

Use `@pytest.mark.parametrize` to test BMI categories for 5 input rows in one test function (each row becomes its own test).

```python
print(run_pytest({"test_param.py": ("import pytest\n\ndef category(bmi):\n"
                                    "    return 'Under' if bmi < 18.5 else 'Normal' if bmi < 25 else 'Over' if bmi < 30 else 'Obese'\n\n"
                                    "@pytest.mark.parametrize('bmi, expected', [(17, 'Under'), (18.5, 'Normal'), (24.9, 'Normal'),\n"
                                    "                                          (29.9, 'Over'), (35, 'Obese')])\n"
                                    "def test_category(bmi, expected):\n    assert category(bmi) == expected\n")}))
```

Output:

```text
5 passed
```

### PYT-I03 · tmp_path

Use the built-in `tmp_path` fixture to test a function that writes a census CSV and reads it back.

```python
print(run_pytest({"test_tmp.py": ("import csv\n\ndef write_census(path, rows):\n    with open(path, 'w', newline='') as f:\n"
                                  "        csv.writer(f).writerows(rows)\n\n"
                                  "def test_census(tmp_path):\n    p = tmp_path / 'census.csv'\n    write_census(p, [['ICU', 5], ['ER', 8]])\n"
                                  "    assert p.read_text().splitlines() == ['ICU,5', 'ER,8']\n")}))
```

Output:

```text
1 passed
```

### PYT-I04 · monkeypatch

Use `monkeypatch.setenv` to test a function that reads `AMERIMED_ENV`, and `monkeypatch.setattr` to replace a function returning today's date.

```python
print(run_pytest({"settings.py": ("import os\nfrom datetime import date\n\ndef env():\n    return os.environ.get('AMERIMED_ENV', 'dev')\n\n"
                                  "def today():\n    return date.today()\n\ndef is_weekend():\n    return today().weekday() >= 5\n"),
                  "test_settings.py": ("from datetime import date\nimport settings\n\ndef test_env(monkeypatch):\n"
                                       "    monkeypatch.setenv('AMERIMED_ENV', 'prod')\n    assert settings.env() == 'prod'\n\n"
                                       "def test_weekend(monkeypatch):\n    monkeypatch.setattr(settings, 'today', lambda: date(2024, 3, 9))\n"
                                       "    assert settings.is_weekend()\n")}))
```

Output:

```text
2 passed
```

### PYT-I05 · capsys

Use `capsys` to capture printed output from a report function and assert on it.

```python
print(run_pytest({"test_capsys.py": ("def print_denied(claims):\n    for c in claims:\n        if c['status'] == 'Denied':\n"
                                     "            print('DENIED', c['claim_id'])\n\n"
                                     "def test_output(capsys):\n    print_denied([{'claim_id': 'C-5003', 'status': 'Denied'},\n"
                                     "                  {'claim_id': 'C-5001', 'status': 'Paid'}])\n"
                                     "    assert capsys.readouterr().out == 'DENIED C-5003\\n'\n")}))
```

Output:

```text
1 passed
```

### PYT-I06 · caplog

Use `caplog` to assert that a WARNING is logged for denied claims.

```python
print(run_pytest({"test_caplog.py": ("import logging\nlog = logging.getLogger('billing')\n\ndef process(c):\n"
                                     "    if c['status'] == 'Denied':\n        log.warning('claim %s denied', c['claim_id'])\n\n"
                                     "def test_warns(caplog):\n    with caplog.at_level(logging.WARNING):\n"
                                     "        process({'claim_id': 'C-5003', 'status': 'Denied'})\n"
                                     "    assert 'C-5003 denied' in caplog.text\n    assert caplog.records[0].levelname == 'WARNING'\n")}))
```

Output:

```text
1 passed
```

### PYT-I07 · conftest.py

Put shared fixtures (`claims`, `paid_claims`) in `conftest.py` so tests in two different files can use them without importing.

```python
print(run_pytest({"amerimed.py": AMERIMED_SRC,
                  "tests/conftest.py": ("import pytest\nfrom amerimed import CLAIMS\n\n@pytest.fixture\ndef claims():\n    return list(CLAIMS)\n\n"
                                        "@pytest.fixture\ndef paid_claims(claims):\n    return [c for c in claims if c['status'] == 'Paid']\n"),
                  "tests/test_a.py": "def test_count(claims):\n    assert len(claims) == 8\n",
                  "tests/test_b.py": "def test_paid(paid_claims):\n    assert all(c['paid'] > 0 for c in paid_claims)\n"}, "tests"))
```

Output:

```text
2 passed
```

### PYT-I08 · Fixture scopes and teardown

Use a `scope="module"` fixture with `yield` for setup/teardown (an in-memory SQLite DB); count setups with a module-level list to show it ran once for
3 tests.

```python
print(run_pytest({"test_scope.py": ("import sqlite3\nimport pytest\nSETUPS = []\n\n@pytest.fixture(scope='module')\ndef db():\n"
                                    "    SETUPS.append(1)\n    con = sqlite3.connect(':memory:')\n    con.execute('CREATE TABLE t (x)')\n"
                                    "    yield con\n    con.close()\n\n"
                                    "def test_1(db):\n    db.execute('INSERT INTO t VALUES (1)')\n\n"
                                    "def test_2(db):\n    assert db.execute('SELECT COUNT(*) FROM t').fetchone()[0] == 1\n\n"
                                    "def test_3(db):\n    assert len(SETUPS) == 1\n")}))
```

Output:

```text
3 passed
```

### PYT-I09 · Parametrized fixtures

Parametrize a fixture over payers (`params=["Medicare", "Aetna", "Cigna"]`) so every test using it runs once per payer.

```python
print(run_pytest({"test_pfix.py": ("import pytest\nRATES = {'Medicare': 0.8, 'Aetna': 0.9, 'Cigna': 0.85}\n\n"
                                   "@pytest.fixture(params=['Medicare', 'Aetna', 'Cigna'])\ndef payer(request):\n    return request.param\n\n"
                                   "def test_rate_between_0_and_1(payer):\n    assert 0 < RATES[payer] <= 1\n")}, "-v"))
```

Output:

```text
3 passed
```

### PYT-I10 · Custom marks

Register custom marks (`slow`, `db`) in `pytest.ini`, mark tests and run only non-slow tests with `-m "not slow"`.

```python
print(run_pytest({"pytest.ini": "[pytest]\nmarkers =\n    slow: long running\n    db: needs a database\n",
                  "test_marks.py": ("import pytest\n\n@pytest.mark.slow\ndef test_big_report():\n    assert True\n\n"
                                    "@pytest.mark.db\ndef test_query():\n    assert True\n\ndef test_fast():\n    assert True\n")},
                 "-m", "not slow"))
```

Output:

```text
2 passed, 1 deselected
```

### PYT-I11 · Mocking an API

Test `get_patient_name(pid)` that calls `requests.get` by monkeypatching `requests.get` with a fake that returns an object with `.json()` and
`.status_code`.

```python
print(run_pytest({"client.py": ("import requests\n\ndef get_patient_name(pid):\n"
                                "    r = requests.get(f'https://api.amerimed.example/patients/{pid}', timeout=5)\n"
                                "    return r.json()['name'] if r.status_code == 200 else None\n"),
                  "test_client.py": ("import client\n\nclass FakeResponse:\n    def __init__(self, status, body):\n"
                                     "        self.status_code, self._body = status, body\n    def json(self):\n        return self._body\n\n"
                                     "def test_found(monkeypatch):\n    monkeypatch.setattr(client.requests, 'get', lambda url, timeout: FakeResponse(200, {'name': 'Maria'}))\n"
                                     "    assert client.get_patient_name(101) == 'Maria'\n\n"
                                     "def test_missing(monkeypatch):\n    monkeypatch.setattr(client.requests, 'get', lambda url, timeout: FakeResponse(404, {}))\n"
                                     "    assert client.get_patient_name(999) is None\n")}))
```

Output:

```text
2 passed
```

### PYT-I12 · Testing database insertion

Test a `db_insertion.py` module that inserts patients into SQLite: use a fixture that creates the schema in a `tmp_path` database file, insert rows,
and assert counts and uniqueness errors.

```python
print(run_pytest({"db_insertion.py": ("import sqlite3\n\ndef connect(path):\n    con = sqlite3.connect(path)\n"
                                      "    con.execute('CREATE TABLE IF NOT EXISTS patients (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')\n    return con\n\n"
                                      "def insert(con, rows):\n    with con:\n        con.executemany('INSERT INTO patients VALUES (?, ?)', rows)\n"),
                  "test_db.py": ("import sqlite3\nimport pytest\nimport db_insertion\n\n@pytest.fixture\ndef con(tmp_path):\n"
                                 "    c = db_insertion.connect(tmp_path / 'test.db')\n    yield c\n    c.close()\n\n"
                                 "def test_insert(con):\n    db_insertion.insert(con, [(101, 'Maria'), (102, 'James')])\n"
                                 "    assert con.execute('SELECT COUNT(*) FROM patients').fetchone()[0] == 2\n\n"
                                 "def test_duplicate(con):\n    db_insertion.insert(con, [(101, 'Maria')])\n"
                                 "    with pytest.raises(sqlite3.IntegrityError):\n        db_insertion.insert(con, [(101, 'Again')])\n")}))
```

Output:

```text
2 passed
```

### PYT-I13 · parametrize with ids

Parametrize claim-routing tests with readable `ids=` and with `pytest.param(..., marks=pytest.mark.xfail)` for a known-wrong case.

```python
print(run_pytest({"test_route.py": ("import pytest\n\ndef route(status, billed):\n    if status == 'Denied':\n"
                                    "        return 'senior appeals' if billed > 1000 else 'appeals'\n    return 'close'\n\n"
                                    "@pytest.mark.parametrize('status, billed, expected', [\n    ('Denied', 1250.5, 'senior appeals'),\n"
                                    "    ('Denied', 980, 'appeals'),\n    ('Paid', 180, 'close'),\n"
                                    "    pytest.param('Pending', 8900, 'state follow-up', marks=pytest.mark.xfail(reason='not implemented')),\n"
                                    "], ids=['big-denial', 'small-denial', 'paid', 'pending'])\n"
                                    "def test_route(status, billed, expected):\n    assert route(status, billed) == expected\n")}, "-v"))
```

Output:

```text
3 passed, 1 xfailed
```

### PYT-I14 · Testing warnings

Use `pytest.warns(DeprecationWarning)` to check that an old function warns.

```python
print(run_pytest({"test_warn.py": ("import warnings\nimport pytest\n\ndef get_pt(pid):\n"
                                   "    warnings.warn('use get_patient', DeprecationWarning)\n    return pid\n\n"
                                   "def test_deprecated():\n    with pytest.warns(DeprecationWarning, match='get_patient'):\n"
                                   "        assert get_pt(101) == 101\n")}))
```

Output:

```text
1 passed
```

### PYT-I15 · Fixture factories

Write a factory fixture `make_claim(**overrides)` that builds valid claim dicts with sensible defaults, and use it in several tests.

```python
print(run_pytest({"test_factory.py": ("import itertools\nimport pytest\n\n@pytest.fixture\ndef make_claim():\n    ids = itertools.count(9000)\n"
                                      "    def make(**overrides):\n        return {'claim_id': f'C-{next(ids)}', 'payer': 'Aetna', 'billed': 100.0,\n"
                                      "                'paid': 0.0, 'status': 'Pending', **overrides}\n    return make\n\n"
                                      "def test_defaults(make_claim):\n    assert make_claim()['status'] == 'Pending'\n\n"
                                      "def test_override(make_claim):\n    c = make_claim(status='Paid', paid=100.0)\n    assert c['paid'] == c['billed']\n\n"
                                      "def test_unique_ids(make_claim):\n    assert make_claim()['claim_id'] != make_claim()['claim_id']\n")}))
```

Output:

```text
3 passed
```

## Advanced

### PYT-A01 · Testing an API with a local server

Write a fixture that starts a tiny local HTTP server (http.server in a thread) serving patient JSON, yields its base URL and shuts it down; test a real
`requests`-based client against it.

```python
server_fixture = '''import json, threading, pytest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def do_GET(self):
        pid = self.path.rsplit("/", 1)[-1]
        body, status = (json.dumps({"patient_id": 101, "name": "Maria Lopez"}), 200) if pid == "101" else ("{}", 404)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body.encode())

@pytest.fixture(scope="session")
def base_url():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
'''
    print(run_pytest({"conftest.py": server_fixture,
                      "test_api.py": ("import requests\n\ndef test_found(base_url):\n"
                                      "    r = requests.get(f'{base_url}/patients/101', timeout=5)\n    assert r.status_code == 200 and r.json()['name'] == 'Maria Lopez'\n\n"
                                      "def test_missing(base_url):\n    assert requests.get(f'{base_url}/patients/999', timeout=5).status_code == 404\n")}))
```

Output:

```text
2 passed
```

### PYT-A02 · Property-based style

Write a parametrized test over 200 seeded random claims checking invariants of `apply_payment` (no external libraries): generate cases in a helper and
use `pytest.mark.parametrize` with the generated list.

```python
print(run_pytest({"test_props.py": ("import random\nimport pytest\n\ndef apply_payment(billed, paid, amount):\n"
                                    "    new = min(billed, paid + amount)\n    return new, 'Paid' if new >= billed else 'Partial'\n\n"
                                    "rng = random.Random(7)\nCASES = []\nfor _ in range(200):\n    billed = round(rng.uniform(1, 9000), 2)\n"
                                    "    CASES.append((billed, round(rng.uniform(0, billed), 2), round(rng.uniform(0, 10000), 2)))\n\n"
                                    "@pytest.mark.parametrize('billed, paid, amount', CASES)\ndef test_invariants(billed, paid, amount):\n"
                                    "    new, status = apply_payment(billed, paid, amount)\n    assert paid <= new <= billed\n"
                                    "    assert (status == 'Paid') == (new >= billed)\n")}))
```

Output:

```text
200 passed
```

### PYT-A03 · Fixtures with request and finalizers

Write a fixture that reads a marker argument (`@pytest.mark.ward("ICU")`) via `request.node.get_closest_marker` to configure the object it returns,
with a default when the marker is absent.

```python
print(run_pytest({"pytest.ini": "[pytest]\nmarkers =\n    ward(name): ward to use\n",
                  "test_marker_fixture.py": ("import pytest\n\n@pytest.fixture\ndef ward(request):\n    m = request.node.get_closest_marker('ward')\n"
                                             "    return {'name': m.args[0] if m else 'ER', 'patients': []}\n\n"
                                             "@pytest.mark.ward('ICU')\ndef test_icu(ward):\n    assert ward['name'] == 'ICU'\n\n"
                                             "def test_default(ward):\n    assert ward['name'] == 'ER'\n")}))
```

Output:

```text
2 passed
```

### PYT-A04 · Snapshot testing

Implement a simple snapshot fixture: on first run it writes the output of a report function to `snapshots/<test>.txt`; later runs compare against it.
Run twice (second run passes), then change the report and show it fails.

```python
conftest = ('''import pytest
from pathlib import Path

@pytest.fixture
def snapshot(request):
    path = Path("snapshots") / f"{request.node.name}.txt"
    def check(text):
        if not path.exists():
            path.parent.mkdir(exist_ok=True)
            path.write_text(text)
        assert text == path.read_text()
    return check
''')
    test = ("from report import report\n\ndef test_report(snapshot):\n    snapshot(report())\n")
    first = run_pytest({"conftest.py": conftest, "test_snap.py": test, "report.py": "def report():\n    return 'C-5001 Paid 144.00\\n'\n"})
    second = run_pytest({})
    changed = run_pytest({"report.py": "def report():\n    return 'C-5001 Paid 150.00\\n'\n"})
    print(first, "|", second, "|", changed)
```

Output:

```text
1 passed | 1 passed | 1 failed
```

### PYT-A05 · Testing async code

Test coroutines without plugins by running them with `asyncio.run` inside regular tests, including a timeout case. (With the pytest-asyncio plugin you
would mark tests `@pytest.mark.asyncio`.)

```python
print(run_pytest({"test_async.py": ("import asyncio\nimport pytest\n\nasync def check(delay):\n    await asyncio.sleep(delay)\n    return 'ok'\n\n"
                                    "def test_ok():\n    assert asyncio.run(check(0.001)) == 'ok'\n\n"
                                    "def test_timeout():\n    with pytest.raises(TimeoutError):\n"
                                    "        asyncio.run(asyncio.wait_for(check(0.2), 0.01))\n")}))
```

Output:

```text
2 passed
```

### PYT-A06 · Coverage of branches

Use pytest's `--durations` and the standard-library `trace` module idea: write tests for a triage function and use `-q --durations=2` to show slowest
tests; explain in a comment how you'd add `pytest-cov` (`pytest --cov=triage --cov-report=term-missing`).

```python
print(run_pytest({"triage.py": "def esi(pain, breathing=True):\n    if not breathing:\n        return 1\n    return 2 if pain >= 8 else 4\n",
                  "test_triage.py": ("import time\nfrom triage import esi\n\ndef test_severe():\n    time.sleep(0.05)\n    assert esi(9) == 2\n\n"
                                     "def test_mild():\n    assert esi(2) == 4\n")}, "--durations=2"))
```

Output:

```text
2 passed
```

### PYT-A07 · Testing with fakes vs mocks

Test a `DischargeService` twice: with `unittest.mock.Mock` (verifying calls) and with a hand-written in-memory fake repository (verifying resulting
state). Explain which is less brittle in a comment.

```python
print(run_pytest({"service.py": ("class DischargeService:\n    def __init__(self, repo):\n        self.repo = repo\n"
                                 "    def discharge(self, pid):\n        rec = self.repo.get(pid)\n        rec['status'] = 'discharged'\n"
                                 "        self.repo.save(rec)\n        return rec\n"),
                  "test_service.py": ("from unittest.mock import Mock\nfrom service import DischargeService\n\n"
                                      "class FakeRepo:\n    def __init__(self):\n        self.rows = {101: {'pid': 101, 'status': 'admitted'}}\n"
                                      "    def get(self, pid):\n        return dict(self.rows[pid])\n    def save(self, rec):\n        self.rows[rec['pid']] = rec\n\n"
                                      "def test_with_mock():\n    repo = Mock()\n    repo.get.return_value = {'pid': 101, 'status': 'admitted'}\n"
                                      "    DischargeService(repo).discharge(101)\n    repo.save.assert_called_once()\n\n"
                                      "def test_with_fake():\n    repo = FakeRepo()\n    DischargeService(repo).discharge(101)\n"
                                      "    assert repo.rows[101]['status'] == 'discharged'\n")}))
```

Output:

```text
2 passed
```

### PYT-A08 · Hooks in conftest

Add a `pytest_collection_modifyitems` hook in conftest.py that automatically marks tests whose name contains `slow` with `@pytest.mark.slow`, then
deselect them with `-m "not slow"`.

```python
print(run_pytest({"pytest.ini": "[pytest]\nmarkers =\n    slow: slow tests\n",
                  "conftest.py": ("import pytest\n\ndef pytest_collection_modifyitems(config, items):\n    for item in items:\n"
                                  "        if 'slow' in item.name:\n            item.add_marker(pytest.mark.slow)\n"),
                  "test_hooks.py": "def test_slow_report():\n    assert True\n\ndef test_quick():\n    assert True\n"}, "-m", "not slow"))
```

Output:

```text
1 passed, 1 deselected
```

### PYT-A09 · Testing CLI with subprocess

Write a CLI script `census.py` (prints the number of patients in a state given as argument) and test it end to end with `subprocess.run` inside pytest,
checking stdout and the exit code for good and bad arguments.

```python
print(run_pytest({"amerimed.py": AMERIMED_SRC,
                  "census.py": ("import sys\nfrom amerimed import PATIENTS\n\nif len(sys.argv) != 2:\n    print('usage: census.py STATE', file=sys.stderr)\n"
                                "    sys.exit(2)\nprint(sum(p['state'] == sys.argv[1].upper() for p in PATIENTS))\n"),
                  "test_cli.py": ("import subprocess, sys\n\ndef run(*args):\n"
                                  "    return subprocess.run([sys.executable, 'census.py', *args], capture_output=True, text=True)\n\n"
                                  "def test_tx():\n    r = run('tx')\n    assert r.returncode == 0 and r.stdout.strip() == '2'\n\n"
                                  "def test_usage():\n    r = run()\n    assert r.returncode == 2 and 'usage' in r.stderr\n")}))
```

Output:

```text
2 passed
```

### PYT-A10 · Data-driven tests from files

Load test cases from a JSON file (`cases/triage_cases.json`) in a `pytest_generate_tests` hook so non-programmers can add cases without editing code.

```python
import json
import os
os.makedirs("cases", exist_ok=True)
json.dump([{"pain": 9, "breathing": True, "expected": 2}, {"pain": 3, "breathing": True, "expected": 4},
           {"pain": 0, "breathing": False, "expected": 1}], open("cases/triage_cases.json", "w"))
print(run_pytest({"conftest.py": ("import json\n\ndef pytest_generate_tests(metafunc):\n    if 'triage_case' in metafunc.fixturenames:\n"
                                  "        cases = json.load(open('cases/triage_cases.json'))\n"
                                  "        metafunc.parametrize('triage_case', cases, ids=[f\"pain{c['pain']}\" for c in cases])\n"),
                  "test_cases.py": ("def esi(pain, breathing):\n    if not breathing:\n        return 1\n    return 2 if pain >= 8 else 4\n\n"
                                    "def test_triage(triage_case):\n    c = triage_case\n    assert esi(c['pain'], c['breathing']) == c['expected']\n")}))
```

Output:

```text
3 passed
```

### PYT-A11 · Testing time

Freeze time for a test without plugins: inject a clock into the code under test and provide a `fixed_clock` fixture; test an "overdue encounter" rule at
several fixed dates using parametrize.

```python
print(run_pytest({"rules.py": ("from datetime import date\n\ndef overdue(enc_date, status, today):\n"
                               "    return status == 'Open' and (today - date.fromisoformat(enc_date)).days > 14\n"),
                  "test_rules.py": ("from datetime import date\nimport pytest\nfrom rules import overdue\n\n"
                                    "@pytest.mark.parametrize('today, expected', [(date(2024, 3, 21), False), (date(2024, 3, 22), True)])\n"
                                    "def test_overdue(today, expected):\n    assert overdue('2024-03-07', 'Open', today) is expected\n\n"
                                    "def test_closed_never_overdue():\n    assert not overdue('2024-01-01', 'Closed', date(2024, 6, 1))\n")}))
```

Output:

```text
3 passed
```

### PYT-A12 · Organising a test suite

Create a small project layout (`src/amerimed_tools/`, `tests/unit/`, `tests/integration/`), configure `pyproject.toml` with `[tool.pytest.ini_options]`
(`testpaths`, `pythonpath`, markers) and run the whole suite, then only unit tests.

```python
files = {
    "pyproject.toml": ('[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
                       'markers = ["integration: needs external systems"]\n'),
    "src/amerimed_tools/__init__.py": "",
    "src/amerimed_tools/billing.py": "def balance(billed, paid):\n    return round(billed - paid, 2)\n",
    "tests/unit/test_billing.py": "from amerimed_tools.billing import balance\n\ndef test_balance():\n    assert balance(180, 144) == 36\n",
    "tests/integration/test_flow.py": ("import pytest\nfrom amerimed_tools.billing import balance\n\n@pytest.mark.integration\n"
                                       "def test_end_to_end():\n    assert balance(5400, 4860) == 540\n"),
}
print(run_pytest(files), "|", run_pytest({}, "tests/unit"))
```

Output:

```text
2 passed | 1 passed
```

### PYT-A13 · Flaky test detection

A test that uses random data without a seed can pass or fail from run to run (flaky). Make it reproducible by seeding the random generator from an
environment variable (`TEST_SEED`), then run the suite 3 times with the same seed and show the outcomes are identical.

```python
import os
test = ("import os, random\n\ndef test_sample_size():\n    rng = random.Random(int(os.environ.get('TEST_SEED', '0')))\n"
        "    sample = [rng.randint(1, 10) for _ in range(5)]\n    assert sum(sample) < 30\n")
os.environ["TEST_SEED"] = "42"
results = [run_pytest({"test_flaky.py": test}) for _ in range(3)]
del os.environ["TEST_SEED"]
print(results, len(set(results)) == 1)
```

Output:

```text
['1 passed', '1 passed', '1 passed'] True
```

### PYT-A14 · Contract tests for two implementations

Run the same test suite against two implementations of a `PatientStore` interface (in-memory dict and SQLite) using a parametrized fixture with
`params=["memory", "sqlite"]`, so both must behave identically.

```python
store_code = '''import sqlite3

class MemoryStore:
    def __init__(self):
        self.rows = {}
    def add(self, pid, name):
        if pid in self.rows:
            raise KeyError(pid)
        self.rows[pid] = name
    def get(self, pid):
        return self.rows.get(pid)
    def count(self):
        return len(self.rows)

class SqliteStore:
    def __init__(self):
        self.con = sqlite3.connect(":memory:")
        self.con.execute("CREATE TABLE p (id INTEGER PRIMARY KEY, name TEXT)")
    def add(self, pid, name):
        try:
            with self.con:
                self.con.execute("INSERT INTO p VALUES (?, ?)", (pid, name))
        except sqlite3.IntegrityError:
            raise KeyError(pid)
    def get(self, pid):
        row = self.con.execute("SELECT name FROM p WHERE id = ?", (pid,)).fetchone()
        return row[0] if row else None
    def count(self):
        return self.con.execute("SELECT COUNT(*) FROM p").fetchone()[0]
'''
    tests = ("import pytest\nfrom stores import MemoryStore, SqliteStore\n\n"
             "@pytest.fixture(params=['memory', 'sqlite'])\ndef store(request):\n"
             "    return MemoryStore() if request.param == 'memory' else SqliteStore()\n\n"
             "def test_add_get(store):\n    store.add(101, 'Maria')\n    assert store.get(101) == 'Maria'\n\n"
             "def test_missing(store):\n    assert store.get(999) is None\n\n"
             "def test_duplicate(store):\n    store.add(101, 'Maria')\n    with pytest.raises(KeyError):\n        store.add(101, 'Again')\n"
             "    assert store.count() == 1\n")
    print(run_pytest({"stores.py": store_code, "test_stores.py": tests}))
```

Output:

```text
6 passed
```

### PYT-A15 · Testing pandas code

Test a pandas transformation (`claims_summary(df)` grouping by payer) with `pandas.testing.assert_frame_equal`, including dtype and index checks.

```python
print(run_pytest({"test_pandas_code.py": ("import pandas as pd\nfrom pandas.testing import assert_frame_equal\n\n"
                                          "def claims_summary(df):\n"
                                          "    return df.groupby('payer', as_index=False)['billed'].sum().sort_values('payer', ignore_index=True)\n\n"
                                          "def test_summary():\n    df = pd.DataFrame({'payer': ['Aetna', 'Cigna', 'Aetna'], 'billed': [100.0, 50.0, 25.0]})\n"
                                          "    expected = pd.DataFrame({'payer': ['Aetna', 'Cigna'], 'billed': [125.0, 50.0]})\n"
                                          "    assert_frame_equal(claims_summary(df), expected)\n")}))
```

Output:

```text
1 passed
```

## Expert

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

```python
import json
    from pathlib import Path
    from amerimed import ENCOUNTERS

    Path("encounters.json").write_text(json.dumps(ENCOUNTERS))
    Path("conftest.py").write_text('''import json
import sqlite3
import pytest

LOG = open("fixture_log.txt", "w")


@pytest.fixture(scope="session")
def db(tmp_path_factory):
    LOG.write("db-setup\\n")
    conn = sqlite3.connect(tmp_path_factory.mktemp("db") / "amerimed.db", isolation_level=None)
    conn.execute("CREATE TABLE encounters (encounter_id INTEGER PRIMARY KEY, patient_id INT, charge REAL)")
    rows = json.load(open("encounters.json"))
    conn.executemany("INSERT INTO encounters VALUES (?, ?, ?)",
                     [(e["encounter_id"], e["patient_id"], e["charge"]) for e in rows])
    yield conn
    conn.close()
    LOG.write("db-teardown\\n")
    LOG.flush()


@pytest.fixture
def tx(db):
    LOG.write("tx-begin\\n")
    db.execute("BEGIN")
    yield db
    db.execute("ROLLBACK")
    LOG.write("tx-rollback\\n")


@pytest.fixture
def make_claim():
    def factory(**overrides):
        return {"claim_id": "C-9000", "encounter_id": 1001, "payer": "Medicare", "billed": 100.0, "paid": 80.0,
                "status": "Paid", **overrides}
    return factory
''')
    Path("test_fixtures.py").write_text('''def count(conn):
    return conn.execute("SELECT COUNT(*) FROM encounters").fetchone()[0]


def test_insert_is_visible_inside_the_test(tx):
    tx.execute("INSERT INTO encounters VALUES (2001, 101, 50.0)")
    assert count(tx) == 11


def test_previous_insert_was_rolled_back(tx):
    assert count(tx) == 10


def test_delete_everything(tx):
    tx.execute("DELETE FROM encounters")
    assert count(tx) == 0


def test_factory(tx, make_claim):
    c = make_claim(status="Denied", paid=0.0)
    assert c["status"] == "Denied" and c["billed"] == 100.0 and count(tx) == 10
''')

    def run_fixture_suite():
        return _pytest("test_fixtures.py")

    code, summary, _ = run_fixture_suite()
    print(code, summary)
    print(Path("fixture_log.txt").read_text().split())
    assert code == 0 and summary == "4 passed"
    assert Path("fixture_log.txt").read_text().split() == ["db-setup", "tx-begin", "tx-rollback", "tx-begin",
                                                          "tx-rollback", "tx-begin", "tx-rollback", "tx-begin",
                                                          "tx-rollback", "db-teardown"]
```

Output:

```text
0 4 passed
['db-setup', 'tx-begin', 'tx-rollback', 'tx-begin', 'tx-rollback', 'tx-begin', 'tx-rollback', 'tx-begin', 'tx-rollback', 'db-teardown']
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

```python
import shutil
    from pathlib import Path
    import amerimed

    shutil.copy(amerimed.__file__, "amerimed.py")
    Path("vitals_rules.py").write_text('''def bp_category(s, d):
    if s > 180 or d > 120:
        return "Crisis"
    if s >= 140 or d >= 90:
        return "Stage 2"
    if s >= 130 or d >= 80:
        return "Stage 1"
    return "Elevated" if s >= 120 else "Normal"
''')
    Path("conftest.py").write_text('''from amerimed import VITALS


def pytest_generate_tests(metafunc):
    if "vital" in metafunc.fixturenames:
        metafunc.parametrize("vital", VITALS, ids=[f"{v['patient_id']}-{v['date']}" for v in VITALS])
''')
    Path("test_params.py").write_text('''import pytest
from vitals_rules import bp_category


@pytest.mark.parametrize("s, d, expected", [
    (118, 76, "Normal"),
    (125, 79, "Elevated"),
    (135, 70, "Stage 1"),
    (120, 95, "Stage 2"),
    pytest.param(180, 110, "Crisis", marks=pytest.mark.xfail(reason="AHA crisis starts above 180, not at 180")),
], ids=["normal", "elevated", "stage1-systolic", "stage2-diastolic", "crisis-boundary"])
def test_table(s, d, expected):
    assert bp_category(s, d) == expected


@pytest.mark.parametrize("s", [100, 119])
@pytest.mark.parametrize("d", [60, 79])
def test_low_combinations_are_normal(s, d):
    assert bp_category(s, d) == "Normal"


def test_vitals_row(vital):
    assert bp_category(vital["systolic"], vital["diastolic"]) in {"Normal", "Elevated", "Stage 1", "Stage 2", "Crisis"}
''')

    def run_param_suite():
        code, summary, _ = _pytest("test_params.py")
        _, _, listing = _pytest("--collect-only", "test_params.py")
        return code, summary, listing

    code, summary, out = run_param_suite()
    print(code, summary)
    assert code == 0 and summary == "16 passed, 1 xfailed"
    assert "test_table[stage2-diastolic]" in out and "test_vitals_row[106-2024-03-01]" in out
```

Output:

```text
0 16 passed, 1 xfailed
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

```python
import shutil
    from pathlib import Path
    import amerimed

    shutil.copy(amerimed.__file__, "amerimed.py")
    Path("reports.py").write_text('''import logging
import os
from datetime import date
from amerimed import ENCOUNTERS

log = logging.getLogger("amerimed.reports")


def daily_report():
    env = os.environ.get("AMERIMED_ENV", "dev")
    today = date.today()
    open_count = sum(e["status"] == "Open" for e in ENCOUNTERS)
    if open_count:
        log.warning("%d encounters still open", open_count)
    text = f"[{env}] {today:%Y-%m-%d}: {len(ENCOUNTERS)} encounters, {open_count} open"
    print(text)
    with open(f"report_{today:%Y%m%d}.txt", "w") as f:
        f.write(text)
    return text
''')
    Path("test_reports.py").write_text('''import datetime
import logging
import reports


class FakeDate(datetime.date):
    @classmethod
    def today(cls):
        return cls(2024, 4, 1)


def setup(monkeypatch, tmp_path, env="prod"):
    monkeypatch.setenv("AMERIMED_ENV", env)
    monkeypatch.setattr(reports, "date", FakeDate)
    monkeypatch.chdir(tmp_path)


def test_prints_summary(monkeypatch, tmp_path, capsys):
    setup(monkeypatch, tmp_path)
    reports.daily_report()
    assert capsys.readouterr().out == "[prod] 2024-04-01: 10 encounters, 3 open\\n"


def test_writes_file_in_tmp(monkeypatch, tmp_path):
    setup(monkeypatch, tmp_path, env="test")
    reports.daily_report()
    assert (tmp_path / "report_20240401.txt").read_text().startswith("[test]")


def test_logs_warning(monkeypatch, tmp_path, caplog):
    setup(monkeypatch, tmp_path)
    with caplog.at_level(logging.WARNING, logger="amerimed.reports"):
        reports.daily_report()
    assert caplog.records[0].getMessage() == "3 encounters still open"
''')

    def run_side_effect_suite():
        return _pytest("test_reports.py")

    code, summary, _ = run_side_effect_suite()
    print(code, summary)
    assert code == 0 and summary == "3 passed"
    assert not list(Path(".").glob("report_*.txt"))
```

Output:

```text
0 3 passed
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

```python
from pathlib import Path

    Path("pytest.ini").write_text("[pytest]\naddopts = --strict-markers\nmarkers =\n"
                                  "    slow: takes a long time (run with --run-slow)\n    db: needs the database\n")
    Path("conftest.py").write_text('''import pytest


def pytest_addoption(parser):
    parser.addoption("--run-slow", action="store_true", help="also run tests marked slow")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--run-slow"):
        return
    skip = pytest.mark.skip(reason="needs --run-slow")
    for item in items:
        if "slow" in item.keywords:
            item.add_marker(skip)
''')
    Path("test_marks.py").write_text('''import pytest


@pytest.mark.db
def test_db_lookup():
    assert True


@pytest.mark.db
@pytest.mark.slow
def test_full_reindex():
    assert True


def test_pure_function():
    assert 1 + 1 == 2
''')

    def run_mark_suite():
        r = {"default": _pytest("test_marks.py")[1],
             "run_slow": _pytest("test_marks.py", "--run-slow")[1],
             "db_not_slow": _pytest("test_marks.py", "-m", "db and not slow")[1]}
        Path("test_typo.py").write_text("import pytest\n\n@pytest.mark.sloww\ndef test_x():\n    pass\n")
        code, _, out = _pytest("test_typo.py")
        r["typo"] = (code, out)
        Path("test_typo.py").unlink()
        return r

    r = run_mark_suite()
    print({k: v if k != "typo" else v[0] for k, v in r.items()})
    assert r["default"] == "2 passed, 1 skipped"
    assert r["run_slow"] == "3 passed"
    assert r["db_not_slow"] == "1 passed, 2 deselected"
    assert r["typo"][0] != 0 and "'sloww' not found" in r["typo"][1]
```

Output:

```text
{'default': '2 passed, 1 skipped', 'run_slow': '3 passed', 'db_not_slow': '1 passed, 2 deselected', 'typo': 2}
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

```python
from pathlib import Path

    Path("submitter.py").write_text('''import requests


class PayerRejected(Exception):
    pass


class ClaimSubmitter:
    def __init__(self, url="https://payer.example/claims"):
        self.url = url

    def submit(self, claim):
        payload = {"id": claim["claim_id"], "amount": claim["billed"], "payer": claim["payer"]}
        for attempt in (1, 2):
            try:
                r = requests.post(self.url, json=payload, timeout=5)
                break
            except requests.Timeout:
                if attempt == 2:
                    raise
        if 400 <= r.status_code < 500:
            raise PayerRejected(r.json()["message"])
        r.raise_for_status()
        return r.json()["claim_number"]
''')
    Path("test_submitter.py").write_text('''import pytest
import requests
import submitter

CLAIM = {"claim_id": "C-5001", "billed": 180.0, "payer": "Medicare"}


class FakeResponse:
    def __init__(self, status, body):
        self.status_code, self._body = status, body

    def json(self):
        return self._body

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(self.status_code)


def fake_post(responses, calls):
    def post(url, json, timeout):
        calls.append(json)
        outcome = responses.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome
    return post


def test_success_and_payload(monkeypatch):
    calls = []
    monkeypatch.setattr(submitter.requests, "post", fake_post([FakeResponse(200, {"claim_number": "MC-1"})], calls))
    assert submitter.ClaimSubmitter().submit(CLAIM) == "MC-1"
    assert calls == [{"id": "C-5001", "amount": 180.0, "payer": "Medicare"}]


def test_rejection_message(monkeypatch):
    monkeypatch.setattr(submitter.requests, "post",
                        fake_post([FakeResponse(422, {"message": "member not found"})], []))
    with pytest.raises(submitter.PayerRejected, match="member not found"):
        submitter.ClaimSubmitter().submit(CLAIM)


def test_one_timeout_then_success(monkeypatch):
    calls = []
    monkeypatch.setattr(submitter.requests, "post",
                        fake_post([requests.Timeout(), FakeResponse(200, {"claim_number": "MC-2"})], calls))
    assert submitter.ClaimSubmitter().submit(CLAIM) == "MC-2" and len(calls) == 2


def test_two_timeouts_raise(monkeypatch):
    monkeypatch.setattr(submitter.requests, "post", fake_post([requests.Timeout(), requests.Timeout()], []))
    with pytest.raises(requests.Timeout):
        submitter.ClaimSubmitter().submit(CLAIM)


def test_server_error_is_not_a_rejection(monkeypatch):
    monkeypatch.setattr(submitter.requests, "post", fake_post([FakeResponse(503, {})], []))
    with pytest.raises(requests.HTTPError):
        submitter.ClaimSubmitter().submit(CLAIM)
''')

    def run_api_suite():
        return _pytest("test_submitter.py")

    code, summary, _ = run_api_suite()
    print(code, summary)
    assert code == 0 and summary == "5 passed"
```

Output:

```text
0 5 passed
```
