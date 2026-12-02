import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A

T = Topic("UT", "47 · unittest (Unit Testing)", "python-libraries/unittest",
          "Subtopics: writing TestCase classes, assertions, setUp/tearDown, running tests programmatically, test "
          "discovery in a `tests/` package, skipping, subTest, testing exceptions, mocking with `unittest.mock`.\n\n"
          "Answers run tests programmatically with the helper `run_tests(*cases)` (shown in the instructor helpers) and "
          "print a short summary. In your project you would run `python -m unittest -v`.")


def run_tests(*cases):
    """Run TestCase classes quietly and return 'ran N, failures F, errors E, skipped S' (helper used by the answers)."""
    import io
    import unittest
    suite = unittest.TestSuite()
    for case in cases:
        suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(case))
    r = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    return f"ran {r.testsRun}, failures {len(r.failures)}, errors {len(r.errors)}, skipped {len(r.skipped)}"


# ---------------- Beginner ----------------
@T.q(B, "First test case", """
Write a function `bmi(kg, m)` and a `TestCase` with one test `test_normal_bmi` using `assertEqual`. Run it.""")
def _():
    import unittest

    def bmi(kg, m):
        return round(kg / m ** 2, 1)

    class TestBmi(unittest.TestCase):
        def test_normal_bmi(self):
            self.assertEqual(bmi(68.5, 1.65), 25.2)

    print(run_tests(TestBmi))

@T.q(B, "Multiple assertions", """
Test a `copay(charge, rate)` function with `assertEqual`, `assertAlmostEqual` (floats) and `assertGreater`.""")
def _():
    import unittest

    def copay(charge, rate=0.2):
        return charge * rate

    class TestCopay(unittest.TestCase):
        def test_values(self):
            self.assertEqual(copay(100), 20)
            self.assertAlmostEqual(copay(0.3, 0.1), 0.03)
            self.assertGreater(copay(5400), 1000)

    print(run_tests(TestCopay))

@T.q(B, "Boolean and membership assertions", """
Test `is_fever(temp)` with `assertTrue`/`assertFalse`, and that `"Warfarin"` is in the drug list with `assertIn`.""")
def _():
    import unittest
    from amerimed import PRESCRIPTIONS

    def is_fever(t):
        return t >= 100.4

    class TestClinical(unittest.TestCase):
        def test_fever(self):
            self.assertTrue(is_fever(101.3))
            self.assertFalse(is_fever(98.6))

        def test_drug_list(self):
            self.assertIn("Warfarin", [r["drug"] for r in PRESCRIPTIONS])

    print(run_tests(TestClinical))

@T.q(B, "A failing test", """
Write a test that fails (expecting the wrong BMI) and show the failure count; then print the assertion message from the result.""")
def _():
    import io
    import unittest

    class TestWrong(unittest.TestCase):
        def test_wrong(self):
            self.assertEqual(round(82 / 1.78 ** 2, 1), 30.0)

    result = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestWrong))
    print(len(result.failures), result.failures[0][1].strip().splitlines()[-1])

@T.q(B, "Testing exceptions", """
Test that `parse_age("abc")` raises `ValueError` using `assertRaises` as a context manager.""")
def _():
    import unittest

    def parse_age(text):
        return int(text)

    class TestParse(unittest.TestCase):
        def test_bad_age(self):
            with self.assertRaises(ValueError):
                parse_age("abc")

    print(run_tests(TestParse))

@T.q(B, "setUp", """
Use `setUp` to build a fresh list of patients for every test so one test's changes don't affect another. Two tests modify the list.""")
def _():
    import copy
    import unittest
    from amerimed import PATIENTS

    class TestPatients(unittest.TestCase):
        def setUp(self):
            self.patients = copy.deepcopy(PATIENTS)

        def test_remove(self):
            self.patients.pop()
            self.assertEqual(len(self.patients), 7)

        def test_count(self):
            self.assertEqual(len(self.patients), 8)

    print(run_tests(TestPatients))

@T.q(B, "tearDown", """
Create a temp file in `setUp` and delete it in `tearDown`; test that the file contains the expected census line.""")
def _():
    import os
    import tempfile
    import unittest

    class TestCensusFile(unittest.TestCase):
        def setUp(self):
            fd, self.path = tempfile.mkstemp(suffix=".txt")
            with os.fdopen(fd, "w") as f:
                f.write("ICU 5\n")

        def tearDown(self):
            os.remove(self.path)

        def test_content(self):
            with open(self.path) as f:
                self.assertEqual(f.read().strip(), "ICU 5")

    print(run_tests(TestCensusFile))

@T.q(B, "assertIsNone / assertIsNotNone", """
Test `find_patient(pid)` returns None for 999 and a dict for 101.""")
def _():
    import unittest
    from amerimed import PATIENTS

    def find_patient(pid):
        return next((p for p in PATIENTS if p["patient_id"] == pid), None)

    class TestFind(unittest.TestCase):
        def test_missing(self):
            self.assertIsNone(find_patient(999))

        def test_found(self):
            self.assertIsNotNone(find_patient(101))
            self.assertIsInstance(find_patient(101), dict)

    print(run_tests(TestFind))

@T.q(B, "Comparing collections", """
Use `assertListEqual`, `assertDictEqual` and `assertCountEqual` (same items, any order) to test functions returning lists/dicts.""")
def _():
    import unittest
    from amerimed import CLAIMS

    def denied_ids():
        return [c["claim_id"] for c in CLAIMS if c["status"] == "Denied"]

    def totals_by_status():
        out = {}
        for c in CLAIMS:
            out[c["status"]] = out.get(c["status"], 0) + 1
        return out

    class TestClaims(unittest.TestCase):
        def test_lists(self):
            self.assertListEqual(denied_ids(), ["C-5003", "C-5008"])
            self.assertCountEqual(denied_ids(), ["C-5008", "C-5003"])

        def test_dict(self):
            self.assertDictEqual(totals_by_status(), {"Paid": 5, "Denied": 2, "Pending": 1})

    print(run_tests(TestClaims))

@T.q(B, "Skipping tests", """
Skip one test unconditionally (`@unittest.skip`) and another conditionally (`@unittest.skipIf(sys.platform == "nonexistent", ...)`). Show the skipped
count.""")
def _():
    import sys
    import unittest

    class TestSkips(unittest.TestCase):
        @unittest.skip("lab interface not available in CI")
        def test_lab_interface(self):
            pass

        @unittest.skipIf(sys.platform == "nonexistent", "not on this platform")
        def test_runs(self):
            self.assertTrue(True)

    print(run_tests(TestSkips))

@T.q(B, "Test naming", """
Show that only methods starting with `test` are run: add a helper method `check_range` and a test method that uses it.""")
def _():
    import unittest

    class TestVitals(unittest.TestCase):
        def check_range(self, value, lo, hi):
            self.assertTrue(lo <= value <= hi, f"{value} not in {lo}-{hi}")

        def test_systolic(self):
            self.check_range(128, 70, 250)

    print(run_tests(TestVitals))

@T.q(B, "Custom failure messages", """
Add a custom `msg=` to an assertion so the failure explains which claim was wrong. Make it fail on purpose and print the message.""")
def _():
    import io
    import unittest
    from amerimed import CLAIMS

    class TestPaid(unittest.TestCase):
        def test_all_paid(self):
            for c in CLAIMS:
                self.assertEqual(c["status"], "Paid", msg=f"claim {c['claim_id']} is {c['status']}")

    r = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestPaid))
    print(r.failures[0][1].strip().splitlines()[-1])

@T.q(B, "assertRaises with message", """
Use `assertRaisesRegex` to check both the exception type and that its message mentions the bad value.""")
def _():
    import unittest

    def set_pain(score):
        if not 0 <= score <= 10:
            raise ValueError(f"pain score {score} must be 0-10")
        return score

    class TestPain(unittest.TestCase):
        def test_range(self):
            with self.assertRaisesRegex(ValueError, r"pain score 12"):
                set_pain(12)

    print(run_tests(TestPain))

@T.q(B, "Testing a class", """
Test a `Ward` class (admit, discharge, is_full) with three test methods.""")
def _():
    import unittest

    class Ward:
        def __init__(self, capacity):
            self.capacity, self.patients = capacity, []

        def admit(self, pid):
            if self.is_full():
                raise RuntimeError("ward full")
            self.patients.append(pid)

        def discharge(self, pid):
            self.patients.remove(pid)

        def is_full(self):
            return len(self.patients) >= self.capacity

    class TestWard(unittest.TestCase):
        def setUp(self):
            self.ward = Ward(1)

        def test_admit(self):
            self.ward.admit(101)
            self.assertEqual(self.ward.patients, [101])

        def test_full(self):
            self.ward.admit(101)
            self.assertTrue(self.ward.is_full())
            with self.assertRaises(RuntimeError):
                self.ward.admit(102)

        def test_discharge(self):
            self.ward.admit(101)
            self.ward.discharge(101)
            self.assertFalse(self.ward.is_full())

    print(run_tests(TestWard))

@T.q(B, "Running from the command line", """
Write a test module file `test_bmi.py` with an `if __name__ == "__main__": unittest.main()` block and run it with `python -m unittest` via
`subprocess`. Print the last line of the output.""")
def _():
    import subprocess
    import sys
    with open("test_bmi.py", "w") as f:
        f.write("import unittest\n\ndef bmi(kg, m):\n    return round(kg / m ** 2, 1)\n\n"
                "class TestBmi(unittest.TestCase):\n    def test_bmi(self):\n        self.assertEqual(bmi(82, 1.78), 25.9)\n\n"
                "if __name__ == '__main__':\n    unittest.main()\n")
    out = subprocess.run([sys.executable, "-m", "unittest", "test_bmi"], capture_output=True, text=True)
    print(out.stderr.strip().splitlines()[-1])

# ---------------- Intermediate ----------------
@T.q(I, "subTest", """
Use `self.subTest` to check BMI categories for several input rows in one test, so each failing row is reported separately.""")
def _():
    import unittest

    def category(bmi):
        return "Underweight" if bmi < 18.5 else "Normal" if bmi < 25 else "Overweight" if bmi < 30 else "Obese"

    class TestCategory(unittest.TestCase):
        def test_table(self):
            for bmi, expected in ((17.0, "Underweight"), (22.0, "Normal"), (27.5, "Overweight"), (31.0, "Obese")):
                with self.subTest(bmi=bmi):
                    self.assertEqual(category(bmi), expected)

    print(run_tests(TestCategory))

@T.q(I, "setUpClass", """
Use `setUpClass` to load expensive shared data once (build a claims index) and count how many times it ran across 3 tests.""")
def _():
    import unittest
    from amerimed import CLAIMS
    loads = []

    class TestClaimsIndex(unittest.TestCase):
        @classmethod
        def setUpClass(cls):
            loads.append(1)
            cls.index = {c["claim_id"]: c for c in CLAIMS}

        def test_paid(self):
            self.assertEqual(self.index["C-5001"]["status"], "Paid")

        def test_denied(self):
            self.assertEqual(self.index["C-5003"]["status"], "Denied")

        def test_size(self):
            self.assertEqual(len(self.index), 8)

    print(run_tests(TestClaimsIndex), "setUpClass ran", len(loads), "time(s)")

@T.q(I, "Mocking a function", """
`get_eligibility(member_id)` calls a slow external API function `call_payer_api`. Test it with `unittest.mock.patch` replacing the API with a fake that
returns a canned response, and assert it was called with the right argument.""")
def _():
    import types
    import unittest
    from unittest import mock
    payer = types.SimpleNamespace(call_payer_api=lambda member_id: {"eligible": False})

    def get_eligibility(member_id):
        response = payer.call_payer_api(member_id)
        return "covered" if response["eligible"] else "not covered"

    class TestEligibility(unittest.TestCase):
        def test_covered(self):
            with mock.patch.object(payer, "call_payer_api", return_value={"eligible": True}) as fake:
                self.assertEqual(get_eligibility("AET-102"), "covered")
                fake.assert_called_once_with("AET-102")

    print(run_tests(TestEligibility))

@T.q(I, "Mocking side effects", """
Use `Mock(side_effect=...)` to simulate an API that fails with `ConnectionError` twice then succeeds, and test a retry function.""")
def _():
    import unittest
    from unittest.mock import Mock

    def fetch_with_retry(fetch, attempts=3):
        for i in range(attempts):
            try:
                return fetch()
            except ConnectionError:
                if i == attempts - 1:
                    raise

    class TestRetry(unittest.TestCase):
        def test_eventually_succeeds(self):
            fetch = Mock(side_effect=[ConnectionError, ConnectionError, {"ok": True}])
            self.assertEqual(fetch_with_retry(fetch), {"ok": True})
            self.assertEqual(fetch.call_count, 3)

        def test_gives_up(self):
            fetch = Mock(side_effect=ConnectionError)
            with self.assertRaises(ConnectionError):
                fetch_with_retry(fetch)

    print(run_tests(TestRetry))

@T.q(I, "Patching time", """
Test `is_overdue(encounter)` that compares against today's date by patching a `today()` function to return a fixed date.""")
def _():
    import types
    import unittest
    from datetime import date
    from unittest import mock
    clock = types.SimpleNamespace(today=date.today)

    def is_overdue(encounter, days=14):
        return encounter["status"] == "Open" and (clock.today() - date.fromisoformat(encounter["date"])).days > days

    class TestOverdue(unittest.TestCase):
        @mock.patch.object(clock, "today", return_value=date(2024, 3, 30))
        def test_overdue(self, _):
            self.assertTrue(is_overdue({"status": "Open", "date": "2024-03-07"}))
            self.assertFalse(is_overdue({"status": "Open", "date": "2024-03-25"}))

    print(run_tests(TestOverdue))

@T.q(I, "Test discovery", """
Create a `tests/` package with two test modules and discover/run them with `unittest.TestLoader().discover("tests")`.""")
def _():
    import io
    import os
    import unittest
    os.makedirs("tests")
    open("tests/__init__.py", "w").close()
    open("tests/test_math.py", "w").write("import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertEqual(1 + 1, 2)\n")
    open("tests/test_text.py", "w").write("import unittest\nclass T(unittest.TestCase):\n    def test_b(self):\n        self.assertIn('ICU', 'ICU ward')\n"
                                          "    def test_c(self):\n        self.assertTrue('ER'.isupper())\n")
    suite = unittest.TestLoader().discover("tests", top_level_dir=".")
    r = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    print(r.testsRun, r.wasSuccessful())

@T.q(I, "expectedFailure", """
Mark a test for a known bug with `@unittest.expectedFailure` and show it counts as an expected failure, not a failure.""")
def _():
    import io
    import unittest

    def age(dob_year, year=2024):
        return year - dob_year  # known bug: ignores whether the birthday has passed

    class TestAge(unittest.TestCase):
        @unittest.expectedFailure
        def test_birthday_not_yet(self):
            self.assertEqual(age(1984), 39)

    r = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestAge))
    print(len(r.failures), len(r.expectedFailures), r.wasSuccessful())

@T.q(I, "Testing output", """
Test a function that prints a report by capturing stdout with `contextlib.redirect_stdout` and asserting on the text.""")
def _():
    import contextlib
    import io
    import unittest
    from amerimed import CLAIMS

    def print_denied():
        for c in CLAIMS:
            if c["status"] == "Denied":
                print(f"DENIED {c['claim_id']}")

    class TestReport(unittest.TestCase):
        def test_output(self):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                print_denied()
            self.assertEqual(buf.getvalue().splitlines(), ["DENIED C-5003", "DENIED C-5008"])

    print(run_tests(TestReport))

@T.q(I, "Testing logs", """
Use `assertLogs` to check that `process_claim` logs a WARNING for Denied claims and `assertNoLogs` (3.10+) for Paid claims.""")
def _():
    import logging
    import unittest
    log = logging.getLogger("amerimed.claims.test")

    def process_claim(c):
        if c["status"] == "Denied":
            log.warning("claim %s denied", c["claim_id"])

    class TestLogging(unittest.TestCase):
        def test_denied(self):
            with self.assertLogs("amerimed.claims.test", level="WARNING") as cm:
                process_claim({"claim_id": "C-5003", "status": "Denied"})
            self.assertIn("C-5003", cm.output[0])

        def test_paid(self):
            with self.assertNoLogs("amerimed.claims.test", level="WARNING"):
                process_claim({"claim_id": "C-5001", "status": "Paid"})

    print(run_tests(TestLogging))

@T.q(I, "Mocking file I/O", """
Test `load_census(path)` without real files using `mock.patch("builtins.open", mock_open(read_data=...))`.""")
def _():
    import unittest
    from unittest import mock

    def load_census(path):
        with open(path) as f:
            return {w: int(n) for w, n in (line.split() for line in f if line.strip())}

    class TestCensus(unittest.TestCase):
        def test_parse(self):
            with mock.patch("builtins.open", mock.mock_open(read_data="ICU 5\nER 8\n")):
                self.assertEqual(load_census("census.txt"), {"ICU": 5, "ER": 8})

    print(run_tests(TestCensus))

@T.q(I, "Testing with temp directories", """
Use `tempfile.TemporaryDirectory` in setUp/tearDown (or `addCleanup`) to test a function that writes daily report files into a folder.""")
def _():
    import os
    import tempfile
    import unittest

    def write_reports(folder, wards):
        for w in wards:
            with open(os.path.join(folder, f"{w}.txt"), "w") as f:
                f.write(f"{w} census\n")

    class TestReports(unittest.TestCase):
        def setUp(self):
            tmp = tempfile.TemporaryDirectory()
            self.addCleanup(tmp.cleanup)
            self.folder = tmp.name

        def test_files_created(self):
            write_reports(self.folder, ["ICU", "ER"])
            self.assertCountEqual(os.listdir(self.folder), ["ICU.txt", "ER.txt"])

    print(run_tests(TestReports))

@T.q(I, "Floating point assertions", """
Test money calculations with `assertAlmostEqual(places=2)` and show why `assertEqual(0.1 + 0.2, 0.3)` fails.""")
def _():
    import unittest

    class TestMoney(unittest.TestCase):
        def test_almost(self):
            self.assertAlmostEqual(0.1 + 0.2, 0.3, places=7)
            self.assertAlmostEqual(1250.5 * 0.0825, 103.17, places=2)

        def test_exact_fails(self):
            self.assertNotEqual(0.1 + 0.2, 0.3)

    print(run_tests(TestMoney))

@T.q(I, "MagicMock objects", """
Test a `notify_patient(patient, sender)` function by passing a `MagicMock` sender, then inspect `call_args` to check the message content.""")
def _():
    import unittest
    from unittest.mock import MagicMock

    def notify_patient(patient, sender):
        if patient.get("email"):
            sender.send(to=patient["email"], subject="Appointment reminder", body=f"Hi {patient['name'].split()[0]}")
            return True
        return False

    class TestNotify(unittest.TestCase):
        def test_sends(self):
            sender = MagicMock()
            self.assertTrue(notify_patient({"name": "Maria Lopez", "email": "m@x.com"}, sender))
            kwargs = sender.send.call_args.kwargs
            self.assertEqual(kwargs["to"], "m@x.com")
            self.assertIn("Maria", kwargs["body"])

        def test_no_email(self):
            sender = MagicMock()
            self.assertFalse(notify_patient({"name": "Robert Chen", "email": None}, sender))
            sender.send.assert_not_called()

    print(run_tests(TestNotify))

@T.q(I, "Programmatic suites", """
Build a `unittest.TestSuite` with only selected tests by name (`TestClass("test_name")`) and run it.""")
def _():
    import io
    import unittest

    class TestMany(unittest.TestCase):
        def test_fast(self):
            self.assertTrue(True)

        def test_slow(self):
            self.assertTrue(True)

        def test_flaky(self):
            self.assertTrue(True)

    suite = unittest.TestSuite([TestMany("test_fast"), TestMany("test_flaky")])
    r = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    print(r.testsRun, r.wasSuccessful())

@T.q(I, "Testing generators and iterators", """
Test a generator `batches(items, n)` produces the right chunks, handles an empty input and doesn't consume the input eagerly (use `itertools.count`
with `islice`).""")
def _():
    import itertools
    import unittest

    def batches(items, n):
        it = iter(items)
        while chunk := list(itertools.islice(it, n)):
            yield chunk

    class TestBatches(unittest.TestCase):
        def test_chunks(self):
            self.assertEqual(list(batches(range(7), 3)), [[0, 1, 2], [3, 4, 5], [6]])

        def test_empty(self):
            self.assertEqual(list(batches([], 3)), [])

        def test_lazy(self):
            gen = batches(itertools.count(), 2)
            self.assertEqual(next(gen), [0, 1])

    print(run_tests(TestBatches))

# ---------------- Advanced ----------------
@T.q(A, "Test fixtures across modules", """
Use module-level `setUpModule`/`tearDownModule` (simulate by a module file) to create an in-memory SQLite database once for all tests in a module, and
run the module's tests.""")
def _():
    import sys
    import importlib
    import io
    import os
    import unittest
    with open("test_db_module.py", "w") as f:
        f.write('''import sqlite3, unittest
CON = None
def setUpModule():
    global CON
    CON = sqlite3.connect(":memory:")
    CON.execute("CREATE TABLE patients (id INT, state TEXT)")
    CON.executemany("INSERT INTO patients VALUES (?, ?)", [(101, "TX"), (102, "NY"), (105, "TX")])
def tearDownModule():
    CON.close()
class TestQueries(unittest.TestCase):
    def test_count(self):
        self.assertEqual(CON.execute("SELECT COUNT(*) FROM patients").fetchone()[0], 3)
    def test_tx(self):
        self.assertEqual(CON.execute("SELECT COUNT(*) FROM patients WHERE state='TX'").fetchone()[0], 2)
''')
    sys.path.insert(0, os.getcwd())
    importlib.invalidate_caches()
    mod = importlib.import_module("test_db_module")
    r = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromModule(mod))
    print(r.testsRun, r.wasSuccessful())

@T.q(A, "Testing a repository with a fake", """
Define a repository interface (`get`, `save`), a real implementation over a dict and a FakeRepository for tests. Test a `DischargeService` that uses
the repository, asserting on the saved state, without touching real storage.""")
def _():
    import unittest

    class FakeRepository:
        def __init__(self, rows):
            self.rows, self.saved = {r["patient_id"]: dict(r) for r in rows}, []

        def get(self, pid):
            return dict(self.rows[pid])

        def save(self, record):
            self.saved.append(record)
            self.rows[record["patient_id"]] = record

    class DischargeService:
        def __init__(self, repo):
            self.repo = repo

        def discharge(self, pid, date):
            rec = self.repo.get(pid)
            if rec.get("status") == "discharged":
                raise ValueError("already discharged")
            rec.update(status="discharged", discharge_date=date)
            self.repo.save(rec)
            return rec

    class TestDischarge(unittest.TestCase):
        def setUp(self):
            self.repo = FakeRepository([{"patient_id": 101, "status": "admitted"}])
            self.svc = DischargeService(self.repo)

        def test_discharge_saves(self):
            self.svc.discharge(101, "2024-03-01")
            self.assertEqual(self.repo.saved[-1]["status"], "discharged")

        def test_double_discharge(self):
            self.svc.discharge(101, "2024-03-01")
            with self.assertRaises(ValueError):
                self.svc.discharge(101, "2024-03-02")

    print(run_tests(TestDischarge))

@T.q(A, "Parameterised test classes", """
Generate test methods dynamically for every row of a CSV-like test table (`load_ndc_cases`) by adding methods to a TestCase class with `setattr`, so
each case appears as its own test.""")
def _():
    import unittest
    cases = [("Metformin", 500, 2, 1000), ("Lisinopril", 10, 1, 10), ("Warfarin", 5, 1, 5), ("Ibuprofen", 400, 3, 1200)]

    def daily_dose(dose_mg, times):
        return dose_mg * times

    class TestDailyDose(unittest.TestCase):
        pass

    for drug, dose, times, expected in cases:
        def test(self, dose=dose, times=times, expected=expected):
            self.assertEqual(daily_dose(dose, times), expected)
        setattr(TestDailyDose, f"test_{drug.lower()}", test)

    print(run_tests(TestDailyDose), sorted(n for n in dir(TestDailyDose) if n.startswith("test_")))

@T.q(A, "Mocking with autospec", """
Show why `autospec=True` matters: a plain Mock accepts a wrong call signature silently, while `create_autospec` raises `TypeError`, catching bugs
where the code calls the dependency incorrectly.""")
def _():
    from unittest import mock

    class PayerClient:
        def submit(self, claim_id, amount):
            raise NotImplementedError

    loose = mock.Mock(spec=None)
    loose.submit("C-5001")  # wrong arguments, no error
    strict = mock.create_autospec(PayerClient, instance=True)
    try:
        strict.submit("C-5001")
    except TypeError as e:
        print("autospec caught the bug:", type(e).__name__)
    strict.submit("C-5001", 180.0)
    strict.submit.assert_called_with("C-5001", 180.0)
    print("loose mock calls:", loose.submit.call_count)

@T.q(A, "Testing exceptions in detail", """
Use `assertRaises` as a context manager to capture the exception object and assert on its attributes (a custom `ClaimError` with `code` and
`claim_id`).""")
def _():
    import unittest

    class ClaimError(Exception):
        def __init__(self, claim_id, code):
            super().__init__(f"{claim_id}: {code}")
            self.claim_id, self.code = claim_id, code

    def submit(claim):
        if claim["paid"] > claim["billed"]:
            raise ClaimError(claim["claim_id"], "OVERPAID")

    class TestSubmit(unittest.TestCase):
        def test_overpaid(self):
            with self.assertRaises(ClaimError) as cm:
                submit({"claim_id": "C-9", "billed": 10, "paid": 20})
            self.assertEqual(cm.exception.code, "OVERPAID")
            self.assertEqual(cm.exception.claim_id, "C-9")

    print(run_tests(TestSubmit))

@T.q(A, "Custom assertions", """
Create a mixin with domain-specific assertions (`assertValidClaim`, `assertBalanced(claims)`) producing clear messages, and use it in two test classes.""")
def _():
    import unittest
    from amerimed import CLAIMS

    class ClaimAssertions:
        def assertValidClaim(self, c):
            self.assertRegex(c["claim_id"], r"^C-\d{4}$", "bad claim id")
            self.assertLessEqual(c["paid"], c["billed"], f"{c['claim_id']} paid more than billed")
            self.assertIn(c["status"], {"Paid", "Denied", "Pending"})

        def assertBalanced(self, claims, expected_outstanding):
            outstanding = round(sum(c["billed"] - c["paid"] for c in claims), 2)
            self.assertEqual(outstanding, expected_outstanding, f"outstanding {outstanding} != {expected_outstanding}")

    class TestAllClaims(ClaimAssertions, unittest.TestCase):
        def test_each_valid(self):
            for c in CLAIMS:
                with self.subTest(claim=c["claim_id"]):
                    self.assertValidClaim(c)

    class TestTotals(ClaimAssertions, unittest.TestCase):
        def test_outstanding(self):
            self.assertBalanced(CLAIMS, round(sum(c["billed"] - c["paid"] for c in CLAIMS), 2))

    print(run_tests(TestAllClaims, TestTotals))

@T.q(A, "Testing time-dependent code", """
Refactor a function that calls `datetime.now()` internally into one that receives a clock, and test business-hours logic at several fixed times
(including weekend and boundary minutes).""")
def _():
    import unittest
    from datetime import datetime

    def clinic_open(clock=datetime.now):
        now = clock()
        return now.weekday() < 5 and (8, 0) <= (now.hour, now.minute) < (17, 0)

    class TestClinicHours(unittest.TestCase):
        def test_times(self):
            cases = [(datetime(2024, 3, 4, 7, 59), False), (datetime(2024, 3, 4, 8, 0), True),
                     (datetime(2024, 3, 4, 16, 59), True), (datetime(2024, 3, 4, 17, 0), False),
                     (datetime(2024, 3, 9, 10, 0), False)]
            for when, expected in cases:
                with self.subTest(when=when):
                    self.assertEqual(clinic_open(lambda w=when: w), expected)

    print(run_tests(TestClinicHours))

@T.q(A, "Coverage", """
Measure which lines of a small function are executed by tests using the standard library `trace` module (count line hits), showing an untested branch.
(Real projects use the `coverage` package: `coverage run -m unittest`.)""")
def _():
    import trace

    def triage(pain, breathing=True):
        if not breathing:
            return 1
        if pain >= 8:
            return 2
        return 4

    tracer = trace.Trace(count=True, trace=False)
    tracer.runfunc(triage, 9)
    tracer.runfunc(triage, 3)
    counts = tracer.results().counts
    code = triage.__code__
    executed = {line for (fname, line), n in counts.items() if fname == code.co_filename}
    body_lines = range(code.co_firstlineno + 1, code.co_firstlineno + 6)
    print("never executed lines (relative):", [l - code.co_firstlineno for l in body_lines if l not in executed])

@T.q(A, "Testing async code", """
Test coroutines with `unittest.IsolatedAsyncioTestCase` (async test methods, `asyncSetUp`) for an async eligibility checker using an `AsyncMock`.""")
def _():
    import unittest
    from unittest.mock import AsyncMock

    async def check_all(client, members):
        return {m: (await client.check(m))["eligible"] for m in members}

    class TestAsyncEligibility(unittest.IsolatedAsyncioTestCase):
        async def asyncSetUp(self):
            self.client = AsyncMock()
            self.client.check.side_effect = lambda m: {"eligible": m.startswith("AET")}

        async def test_check_all(self):
            result = await check_all(self.client, ["AET-1", "CIG-2"])
            self.assertEqual(result, {"AET-1": True, "CIG-2": False})
            self.assertEqual(self.client.check.await_count, 2)

    print(run_tests(TestAsyncEligibility))

@T.q(A, "Golden master testing", """
Protect a report generator against unintended changes with a golden-file test: write the expected output once (`expected_report.txt`), then compare the
current output in a test; show the diff (`difflib.unified_diff`) when it changes.""")
def _():
    import difflib
    import io
    import unittest
    from amerimed import CLAIMS

    def report(claims):
        return "\n".join(f"{c['claim_id']} {c['status']:8} {c['billed']:>9.2f}" for c in claims) + "\n"

    open("expected_report.txt", "w").write(report(CLAIMS))

    class TestReport(unittest.TestCase):
        def test_matches_golden(self):
            expected = open("expected_report.txt").read()
            actual = report(CLAIMS[:-1] + [{**CLAIMS[-1], "status": "Paid"}])
            diff = "".join(difflib.unified_diff(expected.splitlines(True), actual.splitlines(True), "expected", "actual"))
            self.assertEqual(expected, actual, "\n" + diff)

    r = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestReport))
    print([l for l in r.failures[0][1].splitlines() if l.startswith(("-C", "+C"))])

@T.q(A, "Property-style tests", """
Without extra libraries, write a property-style test that generates 500 random claims (seeded) and checks invariants of `apply_payment` (paid never
exceeds billed, status Paid iff fully paid), reporting the first failing example.""")
def _():
    import random
    import unittest

    def apply_payment(claim, amount):
        paid = min(claim["billed"], claim["paid"] + amount)
        return {**claim, "paid": round(paid, 2), "status": "Paid" if round(paid, 2) >= claim["billed"] else "Partial"}

    class TestPaymentProperties(unittest.TestCase):
        def test_invariants(self):
            rng = random.Random(42)
            for _ in range(500):
                billed = round(rng.uniform(1, 10_000), 2)
                claim = {"billed": billed, "paid": round(rng.uniform(0, billed), 2)}
                amount = round(rng.uniform(0, 12_000), 2)
                out = apply_payment(claim, amount)
                with self.subTest(claim=claim, amount=amount):
                    self.assertLessEqual(out["paid"], out["billed"])
                    self.assertEqual(out["status"] == "Paid", out["paid"] >= out["billed"])

    print(run_tests(TestPaymentProperties))

@T.q(A, "Testing CLI programs", """
Test a `main(argv)` CLI function end to end: check the exit code and the captured stdout/stderr for valid input, missing arguments and an unknown
patient.""")
def _():
    import sys
    import argparse
    import contextlib
    import io
    import unittest
    from amerimed import PATIENTS

    def main(argv):
        p = argparse.ArgumentParser(prog="lookup")
        p.add_argument("pid", type=int)
        try:
            args = p.parse_args(argv)
        except SystemExit as e:
            return e.code
        patient = next((x for x in PATIENTS if x["patient_id"] == args.pid), None)
        if patient is None:
            print(f"patient {args.pid} not found", file=sys.stderr)
            return 1
        print(patient["name"])
        return 0

    class TestCli(unittest.TestCase):
        def run_cli(self, argv):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = main(argv)
            return code, out.getvalue().strip(), err.getvalue()

        def test_ok(self):
            self.assertEqual(self.run_cli(["101"])[:2], (0, "Maria Lopez"))

        def test_missing_arg(self):
            self.assertEqual(self.run_cli([])[0], 2)

        def test_unknown(self):
            code, _, err = self.run_cli(["999"])
            self.assertEqual(code, 1)
            self.assertIn("not found", err)

    print(run_tests(TestCli))

@T.q(A, "Test doubles overview", """
Demonstrate the four kinds of test doubles for an `AppointmentService` that depends on a calendar and a notifier: a dummy (unused arg), a stub (canned
answer), a spy/mock (records calls) and a fake (working in-memory implementation). One test each.""")
def _():
    import unittest
    from unittest.mock import Mock

    class AppointmentService:
        def __init__(self, calendar, notifier, audit=None):
            self.calendar, self.notifier, self.audit = calendar, notifier, audit

        def book(self, pid, slot):
            if not self.calendar.is_free(slot):
                return False
            self.calendar.reserve(slot, pid)
            self.notifier.notify(pid, f"booked {slot}")
            return True

    class FakeCalendar:
        def __init__(self):
            self.slots = {}

        def is_free(self, slot):
            return slot not in self.slots

        def reserve(self, slot, pid):
            self.slots[slot] = pid

    class TestDoubles(unittest.TestCase):
        def test_stub_busy(self):
            stub = Mock(**{"is_free.return_value": False})
            self.assertFalse(AppointmentService(stub, Mock(), audit=object()).book(101, "09:00"))

        def test_spy_notifies(self):
            spy = Mock()
            AppointmentService(FakeCalendar(), spy).book(101, "09:00")
            spy.notify.assert_called_once_with(101, "booked 09:00")

        def test_fake_prevents_double_booking(self):
            svc = AppointmentService(FakeCalendar(), Mock())
            self.assertTrue(svc.book(101, "09:00"))
            self.assertFalse(svc.book(102, "09:00"))

    print(run_tests(TestDoubles))

@T.q(A, "Test isolation problems", """
Show a test-order dependency bug: two tests share a module-level list that the first test mutates. Run them in two different orders (custom suite order)
to reveal the problem, then fix it with setUp.""")
def _():
    import io
    import unittest
    SHARED = ["ICU"]

    class Leaky(unittest.TestCase):
        def test_add(self):
            SHARED.append("ER")
            self.assertEqual(len(SHARED), 2)

        def test_initial(self):
            self.assertEqual(SHARED, ["ICU"])

    def run(order):
        SHARED[:] = ["ICU"]
        suite = unittest.TestSuite([Leaky(n) for n in order])
        r = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        return len(r.failures)

    print("initial first:", run(["test_initial", "test_add"]), "failures | add first:", run(["test_add", "test_initial"]), "failures")

    class Fixed(unittest.TestCase):
        def setUp(self):
            self.wards = ["ICU"]

        def test_add(self):
            self.wards.append("ER")
            self.assertEqual(len(self.wards), 2)

        def test_initial(self):
            self.assertEqual(self.wards, ["ICU"])

    print(run_tests(Fixed))

@T.q(A, "Testing database code", """
Test a small data-access layer against an in-memory SQLite database created fresh in `setUp`: insert claims, test a `denial_rate(payer)` query and
transaction rollback on error.""")
def _():
    import sqlite3
    import unittest
    from amerimed import CLAIMS

    def denial_rate(con, payer):
        total, denied = con.execute("SELECT COUNT(*), SUM(status = 'Denied') FROM claims WHERE payer = ?", (payer,)).fetchone()
        return round(denied / total, 2) if total else None

    def add_claims(con, rows):
        with con:
            con.executemany("INSERT INTO claims VALUES (:claim_id, :payer, :status)", rows)

    class TestClaimsDb(unittest.TestCase):
        def setUp(self):
            self.con = sqlite3.connect(":memory:")
            self.con.execute("CREATE TABLE claims (claim_id TEXT PRIMARY KEY, payer TEXT, status TEXT)")
            add_claims(self.con, [{k: c[k] for k in ("claim_id", "payer", "status")} for c in CLAIMS])

        def tearDown(self):
            self.con.close()

        def test_rate(self):
            self.assertEqual(denial_rate(self.con, "Aetna"), 0.33)
            self.assertIsNone(denial_rate(self.con, "Acme"))

        def test_rollback(self):
            with self.assertRaises(sqlite3.IntegrityError):
                add_claims(self.con, [{"claim_id": "C-9001", "payer": "Cigna", "status": "Paid"},
                                      {"claim_id": "C-5001", "payer": "Cigna", "status": "Paid"}])
            self.assertEqual(self.con.execute("SELECT COUNT(*) FROM claims").fetchone()[0], 8)

    print(run_tests(TestClaimsDb))
