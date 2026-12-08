import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("EXC", "14 · Python Exceptions", "python-core-language/python-exceptions",
          "Subtopics: handling exceptions (try/except), handling multiple exceptions, else, finally, else + finally, "
          "raising exceptions and custom exceptions.")

# ---------------- Beginner ----------------
@T.q(B, "Handling exceptions", """
Convert the age text `"forty"` to int inside `try/except ValueError` and print a friendly message.""")
def _():
    try:
        age = int("forty")
    except ValueError:
        print("Age must be a number")

@T.q(B, "Handling exceptions", """
Compute the average length of stay `total_days / patients` with `patients = 0`, catching `ZeroDivisionError`.""")
def _():
    total_days, patients = 42, 0
    try:
        print(total_days / patients)
    except ZeroDivisionError:
        print("No patients discharged yet")

@T.q(B, "Handling exceptions", """
Access `PATIENTS[20]` and catch the `IndexError`; print the error message using `as e`.""")
def _():
    from amerimed import PATIENTS
    try:
        PATIENTS[20]
    except IndexError as e:
        print("IndexError:", e)

@T.q(B, "Handling exceptions", """
Look up the key `"blood_type"` in `PATIENTS[0]` and catch the `KeyError`.""")
def _():
    from amerimed import PATIENTS
    try:
        print(PATIENTS[0]["blood_type"])
    except KeyError as e:
        print("Missing field:", e)

@T.q(B, "Handling exceptions", """
Add the charge of encounter 1010 (None) to a total of 100 and catch the `TypeError`.""")
def _():
    from amerimed import ENCOUNTERS
    try:
        total = 100 + ENCOUNTERS[9]["charge"]
    except TypeError as e:
        print("TypeError:", e)

@T.q(B, "Handling multiple exceptions", """
Write one `try` with two `except` blocks (ValueError and ZeroDivisionError) to compute `int(dose_text) / int(times_text)` for
the pairs `("500", "2")`, `("500", "0")`, `("abc", "2")`.""")
def _():
    for dose_text, times_text in [("500", "2"), ("500", "0"), ("abc", "2")]:
        try:
            print(int(dose_text) / int(times_text))
        except ValueError:
            print("not a number:", dose_text, times_text)
        except ZeroDivisionError:
            print("times per day cannot be 0")

@T.q(B, "Handling multiple exceptions", """
Catch two exception types in one `except (KeyError, IndexError) as e` block when reading `PATIENTS[i][field]` for
`(0, "name")`, `(0, "fax")` and `(50, "name")`.""")
def _():
    from amerimed import PATIENTS
    for i, field in [(0, "name"), (0, "fax"), (50, "name")]:
        try:
            print(PATIENTS[i][field])
        except (KeyError, IndexError) as e:
            print(type(e).__name__, e)

@T.q(B, "Using else", """
Use `try/except/else`: parse `"72"` as a heart rate; in `else` print `Heart rate saved`.""")
def _():
    try:
        hr = int("72")
    except ValueError:
        print("invalid")
    else:
        print("Heart rate saved:", hr)

@T.q(B, "Using finally", """
Use `finally` to always print `Closing chart` whether or not the code fails. Run it once with success and once with an error.""")
def _():
    for text in ["98.6", "hot"]:
        try:
            print(float(text))
        except ValueError:
            print("bad temperature")
        finally:
            print("Closing chart")

@T.q(B, "Raising exceptions", """
Write `set_pain_score(score)` that raises `ValueError("pain score must be 0-10")` for values outside 0-10. Call it with 5
and 12 (catch the error).""")
def _():
    def set_pain_score(score):
        if not 0 <= score <= 10:
            raise ValueError("pain score must be 0-10")
        return score

    print(set_pain_score(5))
    try:
        set_pain_score(12)
    except ValueError as e:
        print(e)

@T.q(B, "Raising exceptions", """
Raise a `TypeError` in `days_supply(days)` when `days` is not an int. Test with 30 and "30".""")
def _():
    def days_supply(days):
        if not isinstance(days, int):
            raise TypeError(f"days must be int, got {type(days).__name__}")
        return days

    for d in (30, "30"):
        try:
            print(days_supply(d))
        except TypeError as e:
            print(e)

@T.q(B, "Custom exceptions", """
Define `class PatientNotFoundError(Exception)` and raise it from `get_patient(pid)` when the id is not in PATIENTS.
Catch it for 999.""")
def _():
    from amerimed import PATIENTS

    class PatientNotFoundError(Exception):
        pass

    def get_patient(pid):
        for p in PATIENTS:
            if p["patient_id"] == pid:
                return p
        raise PatientNotFoundError(f"patient {pid} not found")

    print(get_patient(101)["name"])
    try:
        get_patient(999)
    except PatientNotFoundError as e:
        print("Error:", e)

@T.q(B, "Handling exceptions", """
Open a file `missing_report.txt` that does not exist and catch `FileNotFoundError`.""")
def _():
    try:
        open("missing_report.txt")
    except FileNotFoundError as e:
        print("File not found:", e.filename)

@T.q(B, "Handling exceptions", """
Show the exception type and message for `"Maria" + 5`, `[1, 2].remove(3)` and `{}["x"]` using a loop over lambdas.""")
def _():
    for action in (lambda: "Maria" + 5, lambda: [1, 2].remove(3), lambda: {}["x"]):
        try:
            action()
        except Exception as e:
            print(type(e).__name__, "-", e)

@T.q(B, "Using else and finally", """
Combine `try/except/else/finally` to divide a paid amount by a billed amount: print the rate in `else`, the error in `except`
and `done` in `finally`. Use claims C-5001 and a fake claim with billed 0.""")
def _():
    from amerimed import CLAIMS
    for c in (CLAIMS[0], {"claim_id": "X", "paid": 10, "billed": 0}):
        try:
            rate = c["paid"] / c["billed"]
        except ZeroDivisionError:
            print(c["claim_id"], "billed is 0")
        else:
            print(c["claim_id"], f"{rate:.0%}")
        finally:
            print("done", c["claim_id"])

# ---------------- Intermediate ----------------
@T.q(I, "Handling exceptions", """
Parse every line in INTAKE_LINES into `(int id, name, date, state)`. Bad lines must not stop the loop: collect
`(line_number, error)` for failures and print the good records and the error report.""")
def _():
    from datetime import date
    from amerimed import INTAKE_LINES
    good, errors = [], []
    for n, line in enumerate(INTAKE_LINES + ["10x | Bad Id | 2000-01-01 | TX", "106 | Bad Date | 2000-13-01 | FL"], 1):
        try:
            pid, name, dob, state = (x.strip() for x in line.split("|"))
            good.append((int(pid), name.title(), date.fromisoformat(dob), state.upper()))
        except ValueError as e:
            errors.append((n, str(e)))
    print([g[:2] for g in good])
    for e in errors:
        print("line", *e)

@T.q(I, "Exception hierarchy", """
Show that the order of `except` blocks matters: catching `Exception` before `ValueError` makes the second unreachable.
Print the MRO of `ZeroDivisionError` and `KeyError` to show their parents.""")
def _():
    try:
        int("x")
    except ValueError:
        print("specific handler first: ValueError")
    except Exception:
        print("generic")
    print([c.__name__ for c in ZeroDivisionError.__mro__])
    print([c.__name__ for c in KeyError.__mro__])

@T.q(I, "Using finally", """
Show that `finally` runs even when the function returns inside `try` or raises. Then explain in a comment why you must
never `return` inside `finally` (Python 3.14 even warns about it).""")
def _():
    def f(fail):
        try:
            if fail:
                raise ValueError("bad chart")
            return "from try"
        finally:
            print("  finally ran")

    print(f(False))
    try:
        f(True)
    except ValueError as e:
        print("caller still sees:", e)
    # a `return` in finally would replace the try's return value AND silently swallow the ValueError

@T.q(I, "Raising exceptions", """
Re-raise an exception after logging it: in `load_claim(cid)` catch `KeyError`, print a log line, then `raise` again so the
caller still sees it.""")
def _():
    from amerimed import CLAIMS
    claims = {c["claim_id"]: c for c in CLAIMS}

    def load_claim(cid):
        try:
            return claims[cid]
        except KeyError:
            print(f"LOG: claim {cid} missing")
            raise

    try:
        load_claim("C-9999")
    except KeyError as e:
        print("caller got KeyError", e)

@T.q(I, "Exception chaining", """
Convert a low-level error into a domain error with `raise ... from e`: `parse_dose("500mg")` raises
`DoseError("invalid dose '500mg'")` from the ValueError. Print the new error and its `__cause__`.""")
def _():
    class DoseError(Exception):
        pass

    def parse_dose(text):
        try:
            return int(text)
        except ValueError as e:
            raise DoseError(f"invalid dose {text!r}") from e

    try:
        parse_dose("500mg")
    except DoseError as e:
        print(e, "| cause:", repr(e.__cause__))

@T.q(I, "Custom exceptions", """
Create an exception hierarchy: `BillingError(Exception)` with children `ClaimDeniedError` and `PayerTimeoutError`. Raise each
from a function and handle both with one `except BillingError` while still printing the specific class.""")
def _():
    class BillingError(Exception):
        pass

    class ClaimDeniedError(BillingError):
        pass

    class PayerTimeoutError(BillingError):
        pass

    def submit(claim):
        if claim["status"] == "Denied":
            raise ClaimDeniedError(claim["claim_id"])
        if claim["payer"] == "Medicaid":
            raise PayerTimeoutError(claim["payer"])
        return "accepted"

    from amerimed import CLAIMS
    for c in CLAIMS[:5]:
        try:
            print(c["claim_id"], submit(c))
        except BillingError as e:
            print(c["claim_id"], type(e).__name__, e)

@T.q(I, "Custom exceptions", """
Give a custom exception extra attributes: `InvalidVitalError(field, value, allowed)` with a helpful `__str__`. Validate each
VITALS row (systolic 70-250, heart_rate 30-220 or None, temp 90-110) plus one bad row.""")
def _():
    from amerimed import VITALS

    class InvalidVitalError(Exception):
        def __init__(self, field, value, allowed):
            super().__init__(field, value, allowed)
            self.field, self.value, self.allowed = field, value, allowed

        def __str__(self):
            return f"{self.field}={self.value!r} outside {self.allowed}"

    limits = {"systolic": (70, 250), "heart_rate": (30, 220), "temp_f": (90, 110)}

    def validate(v):
        for field, (lo, hi) in limits.items():
            value = v[field]
            if value is not None and not lo <= value <= hi:
                raise InvalidVitalError(field, value, (lo, hi))

    for v in VITALS + [{"patient_id": 999, "systolic": 300, "heart_rate": 80, "temp_f": 98.6}]:
        try:
            validate(v)
        except InvalidVitalError as e:
            print(v["patient_id"], "invalid:", e, "| field attr:", e.field)
    print("validated", len(VITALS) + 1, "rows")

@T.q(I, "Context managers", """
Use `with open(...)` to write a file and show that the file is closed even when an exception happens inside the block.""")
def _():
    try:
        with open("note.txt", "w") as f:
            f.write("BP 128/82\n")
            raise RuntimeError("power cut while writing")
    except RuntimeError as e:
        print(e, "| closed:", f.closed)
    print(open("note.txt").read().strip())

@T.q(I, "Handling exceptions", """
Write `safe_float(text, default=None)` and use it to parse a list of lab values `["5.4", "", "N/A", "7.1", "<0.5"]`.
Print how many failed.""")
def _():
    def safe_float(text, default=None):
        try:
            return float(text)
        except (TypeError, ValueError):
            return default

    values = [safe_float(v) for v in ["5.4", "", "N/A", "7.1", "<0.5"]]
    print(values, "failed:", values.count(None))

@T.q(I, "assert", """
Use `assert` to check an internal invariant (claim paid never exceeds billed) for every claim, and show what an
`AssertionError` looks like for a broken claim. Explain in a comment why `assert` must not be used for user input validation.""")
def _():
    from amerimed import CLAIMS
    for c in CLAIMS:
        assert c["paid"] <= c["billed"], f"{c['claim_id']} overpaid"
    try:
        bad = {"claim_id": "X", "billed": 100, "paid": 150}
        assert bad["paid"] <= bad["billed"], f"{bad['claim_id']} overpaid"
    except AssertionError as e:
        print("AssertionError:", e)
    # asserts are removed with `python -O`, so they can't protect against bad input

@T.q(I, "Using else", """
Write a retry loop that tries up to 3 times to "read" a lab result from a function that fails twice (use an iterator of
outcomes). Use `try/except/else` with `break` in `else`, and `for/else` to report total failure.""")
def _():
    outcomes = iter([TimeoutError("lab system busy"), ConnectionError("network"), "Glucose 105 mg/dL"])

    def read_result():
        o = next(outcomes)
        if isinstance(o, Exception):
            raise o
        return o

    for attempt in range(1, 4):
        try:
            result = read_result()
        except (TimeoutError, ConnectionError) as e:
            print(f"attempt {attempt} failed: {e}")
        else:
            print("got", result)
            break
    else:
        print("all attempts failed")

@T.q(I, "Handling multiple exceptions", """
Write `charge_for(encounter_id)` that can fail with: unknown encounter (`LookupError`), missing charge (`ValueError`). Call
it for 1001, 1010 and 9999 and handle each case differently.""")
def _():
    from amerimed import ENCOUNTERS
    enc = {e["encounter_id"]: e for e in ENCOUNTERS}

    def charge_for(eid):
        if eid not in enc:
            raise LookupError(f"no encounter {eid}")
        if enc[eid]["charge"] is None:
            raise ValueError(f"encounter {eid} has no charge yet")
        return enc[eid]["charge"]

    for eid in (1001, 1010, 9999):
        try:
            print(eid, charge_for(eid))
        except LookupError as e:
            print("lookup:", e)
        except ValueError as e:
            print("pending:", e)

@T.q(I, "Traceback", """
Capture a full traceback as a string with `traceback.format_exc()` inside an `except` and print only its last line.""")
def _():
    import traceback
    try:
        {}["patient"]
    except KeyError:
        tb = traceback.format_exc()
        print(tb.strip().splitlines()[-1])

@T.q(I, "Raising exceptions", """
Write `transfer(patient_id, from_ward, to_ward, wards)` that validates inputs and raises the most appropriate built-in
exception: `KeyError` unknown ward, `ValueError` patient not in from_ward, `RuntimeError` destination full (cap 2).""")
def _():
    wards = {"ICU": [101], "ER": [102, 103], "Ward": []}

    def transfer(pid, src, dst, wards):
        if src not in wards or dst not in wards:
            raise KeyError(f"unknown ward {src if src not in wards else dst}")
        if pid not in wards[src]:
            raise ValueError(f"patient {pid} is not in {src}")
        if len(wards[dst]) >= 2:
            raise RuntimeError(f"{dst} is full")
        wards[src].remove(pid)
        wards[dst].append(pid)

    for args in [(101, "ICU", "Ward"), (101, "ICU", "Ward"), (102, "ER", "Roof"), (103, "ER", "ICU"), (102, "ER", "ICU")]:
        try:
            transfer(*args, wards)
            print(args, "ok", wards)
        except (KeyError, ValueError, RuntimeError) as e:
            print(args, type(e).__name__, e)

@T.q(I, "Using finally", """
Simulate acquiring and releasing a bed lock: `acquire()` prints `locked`, the work may fail, and `release()` must always
run in `finally`. Run one success and one failure.""")
def _():
    def process(fail):
        print("locked")
        try:
            if fail:
                raise RuntimeError("chart update failed")
            print("work done")
        finally:
            print("released")

    for fail in (False, True):
        try:
            process(fail)
        except RuntimeError as e:
            print("error:", e)

# ---------------- Advanced ----------------
@T.q(A, "Context managers", """
Write a context manager class `Transaction` for a dict-based "database": on enter it snapshots the data, on exit with an
exception it restores the snapshot and suppresses nothing. Show a successful update and a rolled-back one.""")
def _():
    import copy

    class Transaction:
        def __init__(self, db):
            self.db = db

        def __enter__(self):
            self.snapshot = copy.deepcopy(self.db)
            return self.db

        def __exit__(self, exc_type, exc, tb):
            if exc_type is not None:
                self.db.clear()
                self.db.update(self.snapshot)
                print("  rolled back:", exc)
            return False

    db = {"beds_free": 3, "admitted": []}
    with Transaction(db) as t:
        t["beds_free"] -= 1
        t["admitted"].append(101)
    try:
        with Transaction(db) as t:
            t["beds_free"] -= 1
            t["admitted"].append(102)
            raise ValueError("insurance check failed")
    except ValueError:
        pass
    print(db)

@T.q(A, "Exception groups", """
Validate many claims at once and raise all problems together with `ExceptionGroup`. Handle them with `except*` separately
for `ValueError` and `KeyError` (Python 3.11+).""")
def _():
    from amerimed import CLAIMS

    def validate_all(claims):
        errors = []
        for c in claims:
            if c["paid"] > c["billed"]:
                errors.append(ValueError(f"{c['claim_id']} overpaid"))
            if "payer" not in c:
                errors.append(KeyError(f"{c['claim_id']} has no payer"))
        if errors:
            raise ExceptionGroup("claim validation failed", errors)

    bad = CLAIMS + [{"claim_id": "X1", "billed": 10, "paid": 20, "payer": "Aetna"}, {"claim_id": "X2", "billed": 5, "paid": 0}]
    try:
        validate_all(bad)
    except* ValueError as eg:
        print("value problems:", [str(e) for e in eg.exceptions])
    except* KeyError as eg:
        print("missing keys:", [str(e) for e in eg.exceptions])

@T.q(A, "Custom exceptions", """
Design an error-code system: `AmeriMedError` base with class attributes `code` and `http_status`, subclasses
`NotFound(404)`, `Conflict(409)`, `ValidationFailed(422)`. Write `to_response(exc)` that turns any exception into a dict
(unknown exceptions -> 500 without leaking the message).""")
def _():
    class AmeriMedError(Exception):
        code, http_status = "AMR-000", 500

    class NotFound(AmeriMedError):
        code, http_status = "AMR-404", 404

    class Conflict(AmeriMedError):
        code, http_status = "AMR-409", 409

    class ValidationFailed(AmeriMedError):
        code, http_status = "AMR-422", 422

    def to_response(exc):
        if isinstance(exc, AmeriMedError):
            return {"status": exc.http_status, "code": exc.code, "message": str(exc)}
        return {"status": 500, "code": "AMR-500", "message": "internal error"}

    for exc in (NotFound("patient 999"), Conflict("bed 101A already assigned"), ValidationFailed("dob in future"),
                ZeroDivisionError("secret detail")):
        print(to_response(exc))

@T.q(A, "Context managers", """
Use `contextlib.suppress`, `contextlib.contextmanager` and `ExitStack`: (a) delete a temp file that may not exist,
(b) a `timer(label)` context manager, (c) open three report files at once with ExitStack and write to all.""")
def _():
    import os
    import time
    from contextlib import ExitStack, contextmanager, suppress

    with suppress(FileNotFoundError):
        os.remove("does_not_exist.tmp")
    print("(a) no error")

    @contextmanager
    def timer(label):
        start = time.perf_counter()
        try:
            yield
        finally:
            print(f"(b) {label} took {'<1s' if time.perf_counter() - start < 1 else 'long'}")

    with timer("census"):
        sum(range(100_000))

    names = ["icu.txt", "er.txt", "ward.txt"]
    with ExitStack() as stack:
        files = [stack.enter_context(open(n, "w")) for n in names]
        for f in files:
            f.write("census ok\n")
    print("(c)", all(open(n).read() == "census ok\n" for n in names))

@T.q(A, "Exception chaining", """
Show implicit chaining (`__context__`, "During handling of the above exception...") vs explicit (`from e`, `__cause__`) vs
suppressed (`from None`). Print the three attributes for each case.""")
def _():
    def implicit():
        try:
            {}["x"]
        except KeyError:
            raise ValueError("lookup failed")

    def explicit():
        try:
            {}["x"]
        except KeyError as e:
            raise ValueError("lookup failed") from e

    def hidden():
        try:
            {}["x"]
        except KeyError:
            raise ValueError("lookup failed") from None

    for fn in (implicit, explicit, hidden):
        try:
            fn()
        except ValueError as e:
            print(fn.__name__, "cause:", repr(e.__cause__), "context:", repr(e.__context__),
                  "suppress:", e.__suppress_context__)

@T.q(A, "Retry decorator", """
Write a decorator `retry(times, exceptions, backoff)` that retries a function on the listed exceptions, recording the
(simulated) waits without sleeping, and re-raises the last error when out of attempts. Test with a flaky payer API.""")
def _():
    import functools

    def retry(times, exceptions, backoff=0.1):
        def deco(fn):
            @functools.wraps(fn)
            def wrapper(*args, **kwargs):
                wait = backoff
                for attempt in range(1, times + 1):
                    try:
                        return fn(*args, **kwargs)
                    except exceptions as e:
                        if attempt == times:
                            raise
                        print(f"  attempt {attempt} failed ({e}); waiting {wait:.1f}s")
                        wait *= 2
            return wrapper
        return deco

    results = iter([TimeoutError("slow"), TimeoutError("slow"), "paid", TimeoutError("x"), TimeoutError("x"),
                    TimeoutError("x")])

    @retry(3, (TimeoutError,))
    def submit():
        r = next(results)
        if isinstance(r, Exception):
            raise r
        return r

    print(submit())
    try:
        submit()
    except TimeoutError as e:
        print("gave up:", e)

@T.q(A, "Exceptions vs return codes", """
Compare EAFP ("easier to ask forgiveness") and LBYL ("look before you leap") for reading nested optional fields from 1,000
records where 10% are missing data. Implement both and time them; explain when each is preferable.""")
def _():
    import timeit
    records = [{"vitals": {"hr": 70 + i % 30}} if i % 10 else {} for i in range(1000)]

    def eafp():
        out = []
        for r in records:
            try:
                out.append(r["vitals"]["hr"])
            except KeyError:
                out.append(None)
        return out

    def lbyl():
        return [r["vitals"]["hr"] if "vitals" in r and "hr" in r["vitals"] else None for r in records]

    print(eafp() == lbyl())
    t1, t2 = timeit.timeit(eafp, number=50), timeit.timeit(lbyl, number=50)
    print("both ran:", t1 > 0 and t2 > 0)
    # EAFP is idiomatic and fast when failures are rare; LBYL is better when failures are common
    # (exceptions are expensive) or when checking avoids races is impossible anyway.

@T.q(A, "Logging exceptions", """
Use the `logging` module to log an exception with its traceback (`logger.exception`) into a `StringIO` stream, then print the
first and last lines of the captured log.""")
def _():
    import io
    import logging
    stream = io.StringIO()
    logger = logging.getLogger("amerimed.billing.demo")
    logger.handlers[:] = [logging.StreamHandler(stream)]
    logger.propagate = False
    try:
        1250.5 / 0
    except ZeroDivisionError:
        logger.exception("failed to compute collection rate for C-5003")
    lines = stream.getvalue().strip().splitlines()
    print(lines[0])
    print(lines[-1])

@T.q(A, "Custom exceptions", """
Make a custom exception copyable/picklable: `ClaimError(claim_id, reason)` must survive `copy.deepcopy` (which uses the same
`__reduce__` mechanism as `pickle`, e.g. when errors cross process boundaries) with its attributes intact. Pass all
constructor args to `super().__init__`. Show the bug when you don't.""")
def _():
    import copy

    class BadClaimError(Exception):
        def __init__(self, claim_id, reason):
            super().__init__(f"{claim_id}: {reason}")
            self.claim_id, self.reason = claim_id, reason

    class ClaimError(Exception):
        def __init__(self, claim_id, reason):
            super().__init__(claim_id, reason)
            self.claim_id, self.reason = claim_id, reason

        def __str__(self):
            return f"{self.claim_id}: {self.reason}"

    try:
        copy.deepcopy(BadClaimError("C-5003", "denied"))  # rebuilt as BadClaimError(*self.args) -> 1 arg only
    except TypeError as e:
        print("bad version fails:", e)
    e = copy.deepcopy(ClaimError("C-5003", "denied"))
    print("good version:", e, e.claim_id)

@T.q(A, "Validation framework", """
Build a small validator that collects ALL errors for a patient record instead of stopping at the first: each rule is a
function raising `ValueError`; `validate(record, rules)` returns a list of messages. Rules: name has two parts, dob is a
valid past date, state is 2 upper-case letters, email contains `@` if present.""")
def _():
    from datetime import date
    from amerimed import PATIENTS

    def name_rule(r):
        if len(r["name"].split()) < 2:
            raise ValueError("name needs first and last name")

    def dob_rule(r):
        d = date.fromisoformat(r["dob"])
        if d > date(2024, 12, 31):
            raise ValueError("dob in the future")

    def state_rule(r):
        if not (len(r["state"]) == 2 and r["state"].isalpha() and r["state"].isupper()):
            raise ValueError(f"bad state {r['state']!r}")

    def email_rule(r):
        if r.get("email") and "@" not in r["email"]:
            raise ValueError("bad email")

    def validate(record, rules):
        errors = []
        for rule in rules:
            try:
                rule(record)
            except (ValueError, KeyError) as e:
                errors.append(f"{rule.__name__}: {e}")
        return errors

    rules = [name_rule, dob_rule, state_rule, email_rule]
    print(all(not validate(p, rules) for p in PATIENTS))
    print(validate({"name": "Cher", "dob": "2030-01-01", "state": "tx", "email": "nope"}, rules))

@T.q(A, "warnings", """
Use the `warnings` module to issue a `DeprecationWarning` from an old function `get_pt(pid)` that forwards to
`get_patient(pid)`. Capture warnings with `warnings.catch_warnings(record=True)` and print the message and category.""")
def _():
    import warnings
    from amerimed import PATIENTS

    def get_patient(pid):
        return next(p for p in PATIENTS if p["patient_id"] == pid)

    def get_pt(pid):
        warnings.warn("get_pt() is deprecated; use get_patient()", DeprecationWarning, stacklevel=2)
        return get_patient(pid)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        print(get_pt(102)["name"])
    print(caught[0].category.__name__, "-", caught[0].message)

@T.q(A, "Clean-up", """
Explain resource clean-up order: nested `try/finally` blocks and a `with` inside a loop that raises on the 2nd item. Print
the sequence of enter/exit/finally messages and confirm all resources were released.""")
def _():
    class Resource:
        open_count = 0

        def __init__(self, name):
            self.name = name

        def __enter__(self):
            Resource.open_count += 1
            print("enter", self.name)
            return self

        def __exit__(self, *exc):
            Resource.open_count -= 1
            print("exit", self.name)

    try:
        try:
            for i in range(3):
                with Resource(f"chart-{i}"):
                    if i == 1:
                        raise RuntimeError("bad chart")
        finally:
            print("inner finally")
    except RuntimeError as e:
        print("handled", e)
    finally:
        print("outer finally, open resources:", Resource.open_count)

@T.q(A, "Exception performance", """
Show that raising exceptions in a hot loop is slow: time converting 10,000 values where 50% are invalid, using
`try/except` vs pre-checking with `str.isdigit()`. Print the ratio rounded to 1 decimal (it varies) and conclude.""")
def _():
    import timeit
    values = [str(i) if i % 2 else f"x{i}" for i in range(10_000)]

    def with_try():
        out = 0
        for v in values:
            try:
                out += int(v)
            except ValueError:
                pass
        return out

    def with_check():
        return sum(int(v) for v in values if v.isdigit())

    assert with_try() == with_check()
    ratio = timeit.timeit(with_try, number=20) / timeit.timeit(with_check, number=20)
    print("try/except slower:", ratio > 1)  # exceptions are cheap when rare, costly when common

@T.q(A, "Batch processing", """
Process all ENCOUNTERS into invoices where any row can fail (missing charge, unknown patient, missing claim). Use a
"dead-letter" list: failures are stored with the encounter id, exception type and message; successes continue. At the end
print the success count, the dead letters, and raise a summary `RuntimeError` only if more than 30% failed.""")
def _():
    from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
    patients = {p["patient_id"]: p for p in PATIENTS}
    claims = {c["encounter_id"]: c for c in CLAIMS}

    def invoice(e):
        if e["charge"] is None:
            raise ValueError("no charge")
        patient = patients[e["patient_id"]]
        claim = claims[e["encounter_id"]]
        return {"encounter": e["encounter_id"], "patient": patient["name"],
                "due": round(e["charge"] - claim["paid"], 2)}

    done, dead = [], []
    for e in ENCOUNTERS + [{"encounter_id": 2000, "patient_id": 999, "charge": 50.0}]:
        try:
            done.append(invoice(e))
        except (ValueError, KeyError) as exc:
            dead.append((e["encounter_id"], type(exc).__name__, str(exc)))
    print(len(done), "invoices")
    print(dead)
    try:
        if len(dead) / (len(done) + len(dead)) > 0.3:
            raise RuntimeError(f"{len(dead)} failures: batch rejected")
        print("batch accepted")
    except RuntimeError as e:
        print(e)

@T.q(A, "sys.excepthook", """
Install a custom `sys.excepthook` that prints a one-line friendly message for uncaught `AmeriMedError`s and delegates other
errors to the default hook. Demonstrate by calling the hook directly with an exception (don't crash the run). Restore it.""")
def _():
    import sys

    class AmeriMedError(Exception):
        pass

    default = sys.excepthook

    def friendly_hook(exc_type, exc, tb):
        if issubclass(exc_type, AmeriMedError):
            print(f"AmeriMed error: {exc} (contact the help desk)")
        else:
            default(exc_type, exc, tb)

    sys.excepthook = friendly_hook
    try:
        raise AmeriMedError("chart locked by another user")
    except AmeriMedError as e:
        sys.excepthook(type(e), e, e.__traceback__)
    finally:
        sys.excepthook = default
    print("hook restored:", sys.excepthook is default)


# ---------------- Expert ----------------
@T.q(E, "Custom exceptions (hierarchy)", """
Design an exception hierarchy for the claims engine: `ClaimError` (base, carries `claim_id`), `ValidationError`
(carries a list of `problems`), `PayerError` (carries `payer` and a `retryable` flag) and `DuplicateClaimError`
(a `ValidationError`). `__str__` must include the claim id. Write `submit(claim, seen)` that raises the right one and
`submit_all(claims)` that catches **only** `ClaimError`s, groups failures by exception class name and returns
`(accepted_ids, failures)`. A programming bug (e.g. `KeyError`) must not be swallowed.

Acceptance checks:

```python
from amerimed import CLAIMS
claims = CLAIMS + [CLAIMS[0], {**CLAIMS[1], "claim_id": "C-6000", "billed": -1}, {**CLAIMS[2], "claim_id": "C-6001", "payer": "Humana"}]
ok, failed = submit_all(claims)
assert ok == [c["claim_id"] for c in CLAIMS]
assert failed == {"DuplicateClaimError": ["C-5001"], "ValidationError": ["C-6000"], "PayerError": ["C-6001"]}
assert issubclass(DuplicateClaimError, ValidationError) and issubclass(PayerError, ClaimError)
try:
    submit_all([{"claim_id": "C-1"}]); raise AssertionError
except KeyError:
    pass
```""")
def _():
    from amerimed import CLAIMS

    class ClaimError(Exception):
        def __init__(self, claim_id, message):
            super().__init__(message)
            self.claim_id = claim_id

        def __str__(self):
            return f"[{self.claim_id}] {super().__str__()}"

    class ValidationError(ClaimError):
        def __init__(self, claim_id, problems):
            super().__init__(claim_id, "; ".join(problems))
            self.problems = problems

    class DuplicateClaimError(ValidationError):
        pass

    class PayerError(ClaimError):
        def __init__(self, claim_id, payer, retryable=False):
            super().__init__(claim_id, f"payer {payer!r} not accepted")
            self.payer, self.retryable = payer, retryable

    PAYERS = {"Medicare", "Medicaid", "Aetna", "Cigna"}

    def submit(claim, seen):
        cid = claim["claim_id"]
        if cid in seen:
            raise DuplicateClaimError(cid, ["already submitted"])
        problems = [f"{f} must be >= 0" for f in ("billed", "paid") if claim[f] < 0]
        if problems:
            raise ValidationError(cid, problems)
        if claim["payer"] not in PAYERS:
            raise PayerError(cid, claim["payer"])
        seen.add(cid)

    def submit_all(claims):
        seen, ok, failures = set(), [], {}
        for c in claims:
            try:
                submit(c, seen)
            except ClaimError as e:  # only business errors; bugs propagate
                failures.setdefault(type(e).__name__, []).append(e.claim_id)
                print("rejected:", e)
            else:
                ok.append(c["claim_id"])
        return ok, failures

    claims = CLAIMS + [CLAIMS[0], {**CLAIMS[1], "claim_id": "C-6000", "billed": -1},
                       {**CLAIMS[2], "claim_id": "C-6001", "payer": "Humana"}]
    ok, failed = submit_all(claims)
    assert ok == [c["claim_id"] for c in CLAIMS]
    assert failed == {"DuplicateClaimError": ["C-5001"], "ValidationError": ["C-6000"], "PayerError": ["C-6001"]}
    assert issubclass(DuplicateClaimError, ValidationError) and issubclass(PayerError, ClaimError)
    try:
        submit_all([{"claim_id": "C-1"}])
        raise AssertionError
    except KeyError as e:
        print("bug surfaced:", repr(e))


@T.q(E, "Raising exceptions (chaining with from)", """
Write `load_vitals(raw_rows)` that converts text rows `{"patient_id": "101", "systolic": "128", ...}` to typed rows.
When a value cannot be converted, raise `DataError("row 3, field 'systolic': 'abc' is not an int")` **chained** to the
original exception with `raise ... from err`, so `__cause__` is the `ValueError`. Also show `raise ... from None` for a
missing field, where the `KeyError` context must be hidden (`__suppress_context__` is True).

Acceptance checks:

```python
good = load_vitals([{"patient_id": "101", "systolic": "128", "temp_f": "98.6"}])
assert good == [{"patient_id": 101, "systolic": 128, "temp_f": 98.6}]
try:
    load_vitals([{"patient_id": "101", "systolic": "128", "temp_f": "98.6"}] * 2 + [{"patient_id": "1", "systolic": "abc", "temp_f": "1"}])
except DataError as e:
    assert str(e) == "row 3, field 'systolic': 'abc' is not an int" and isinstance(e.__cause__, ValueError)
try:
    load_vitals([{"patient_id": "101"}])
except DataError as e:
    assert e.__cause__ is None and e.__suppress_context__ and "missing field 'systolic'" in str(e)
```""")
def _():
    class DataError(Exception):
        pass

    TYPES = {"patient_id": int, "systolic": int, "temp_f": float}

    def load_vitals(raw_rows):
        out = []
        for n, raw in enumerate(raw_rows, 1):
            row = {}
            for field, cast in TYPES.items():
                try:
                    text = raw[field]
                except KeyError:
                    raise DataError(f"row {n}: missing field {field!r}") from None
                try:
                    row[field] = cast(text)
                except ValueError as err:
                    raise DataError(f"row {n}, field {field!r}: {text!r} is not an {cast.__name__}") from err
            out.append(row)
        return out

    good = load_vitals([{"patient_id": "101", "systolic": "128", "temp_f": "98.6"}])
    assert good == [{"patient_id": 101, "systolic": 128, "temp_f": 98.6}]
    try:
        load_vitals([{"patient_id": "101", "systolic": "128", "temp_f": "98.6"}] * 2
                    + [{"patient_id": "1", "systolic": "abc", "temp_f": "1"}])
        raise AssertionError
    except DataError as e:
        print(e, "| cause:", repr(e.__cause__))
        assert str(e) == "row 3, field 'systolic': 'abc' is not an int" and isinstance(e.__cause__, ValueError)
    try:
        load_vitals([{"patient_id": "101"}])
        raise AssertionError
    except DataError as e:
        print(e, "| suppressed:", e.__suppress_context__)
        assert e.__cause__ is None and e.__suppress_context__ and "missing field 'systolic'" in str(e)


@T.q(E, "finally and else (resource safety)", """
Write a context-manager-free `transfer_bed(beds, pid, src, dst, log)` that moves a patient between wards in a dict of
sets and **always** appends a line to `log` in `finally`: `"OK"`, or `"FAIL <ExceptionName>"`. The move must be
atomic: if anything fails after the patient was removed from `src`, put them back before re-raising. Use `try/except/
else/finally` and test the four outcomes: success, unknown source ward, patient not in source, destination full
(capacity 2).

Acceptance checks:

```python
beds, log = {"ICU": {101, 102}, "ER": {103}}, []
transfer_bed(beds, 103, "ER", "Ward", log)
beds["Full"] = {7, 8}
for args, exc in (((1, "Ghost", "ICU"), KeyError), ((999, "ICU", "ER"), LookupError), ((101, "ICU", "Full"), OverflowError)):
    try:
        transfer_bed(beds, *args, log); raise AssertionError
    except exc:
        pass
assert beds == {"ICU": {101, 102}, "ER": set(), "Ward": {103}, "Full": {7, 8}}
assert log == ["OK", "FAIL KeyError", "FAIL LookupError", "FAIL OverflowError"]
```""")
def _():
    def transfer_bed(beds, pid, src, dst, log, capacity=2):
        removed = False
        status = "FAIL"
        try:
            ward = beds[src]  # KeyError for an unknown ward
            if pid not in ward:
                raise LookupError(f"{pid} not in {src}")
            ward.remove(pid)
            removed = True
            target = beds.setdefault(dst, set())
            if len(target) >= capacity:
                raise OverflowError(f"{dst} is full")
            target.add(pid)
        except Exception as e:
            status = f"FAIL {type(e).__name__}"
            if removed:
                beds[src].add(pid)  # roll back
            raise
        else:
            status = "OK"
        finally:
            log.append(status)

    beds, log = {"ICU": {101, 102}, "ER": {103}}, []
    transfer_bed(beds, 103, "ER", "Ward", log)
    try:
        transfer_bed(beds, 1, "Ghost", "ICU", log)
    except KeyError:
        pass
    try:
        transfer_bed(beds, 999, "ICU", "ER", log)
    except LookupError:
        pass
    beds["Full"] = {7, 8}
    try:
        transfer_bed(beds, 101, "ICU", "Full", log)
    except OverflowError:
        pass
    print(beds, log)
    assert beds == {"ICU": {101, 102}, "ER": set(), "Ward": {103}, "Full": {7, 8}}
    assert log == ["OK", "FAIL KeyError", "FAIL LookupError", "FAIL OverflowError"]


@T.q(E, "Handling multiple exceptions (retry with backoff)", """
Write `retry(fn, attempts=4, retry_on=(ConnectionError, TimeoutError), base_delay=0.01, sleep=time.sleep)` that calls
`fn()` and retries only on the listed exceptions with exponential backoff (`base_delay * 2**n`). Any other exception
is raised immediately. When all attempts fail, raise the **last** error. Record the delays used (inject `sleep` so the
test does not wait). Test with a fake payer API that fails twice then succeeds.

Acceptance checks:

```python
calls, waits = [], []
def flaky():
    calls.append(1)
    if len(calls) < 3:
        raise (ConnectionError if len(calls) == 1 else TimeoutError)("payer API down")
    return {"status": "Paid"}
assert retry(flaky, sleep=waits.append) == {"status": "Paid"} and waits == [0.01, 0.02]
def always(): raise TimeoutError("still down")
try: retry(always, attempts=3, sleep=waits.append); raise AssertionError
except TimeoutError as e: assert str(e) == "still down"
def bug(): raise ValueError("bad payload")
n = len(waits)
try: retry(bug, sleep=waits.append); raise AssertionError
except ValueError: assert len(waits) == n
```""")
def _():
    import time

    def retry(fn, attempts=4, retry_on=(ConnectionError, TimeoutError), base_delay=0.01, sleep=time.sleep):
        for n in range(attempts):
            try:
                return fn()
            except retry_on as e:
                if n == attempts - 1:
                    raise
                print(f"attempt {n + 1} failed: {type(e).__name__}: {e}")
                sleep(base_delay * 2 ** n)

    calls, waits = [], []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise (ConnectionError if len(calls) == 1 else TimeoutError)("payer API down")
        return {"status": "Paid"}

    assert retry(flaky, sleep=waits.append) == {"status": "Paid"} and waits == [0.01, 0.02]

    def always():
        raise TimeoutError("still down")

    try:
        retry(always, attempts=3, sleep=waits.append)
        raise AssertionError
    except TimeoutError as e:
        assert str(e) == "still down"

    def bug():
        raise ValueError("bad payload")

    n = len(waits)
    try:
        retry(bug, sleep=waits.append)
        raise AssertionError
    except ValueError:
        assert len(waits) == n
    print("waits:", waits)


@T.q(E, "Exception groups (Python 3.11+)", """
When validating a whole batch you want **all** errors, not just the first. Write `validate_batch(rows)` that collects one
`ValueError` per bad VITALS row (systolic outside 70..250, temp outside 90..110, heart rate outside 30..220 when present)
and raises an `ExceptionGroup("vitals batch", errors)` if any. Handle it with `except*` to count errors, and show that
`eg.split(...)` can separate temperature errors from the rest. Add three bad rows to VITALS for the test.

Acceptance checks:

```python
from amerimed import VITALS
bad = [{**VITALS[0], "systolic": 300}, {**VITALS[1], "temp_f": 120.0}, {**VITALS[2], "heart_rate": 10, "temp_f": 80.0}]
validate_batch(VITALS)                     # no error
try:
    validate_batch(VITALS + bad); raise AssertionError
except ExceptionGroup as eg:
    assert len(eg.exceptions) == 4
    temps, rest = eg.split(lambda e: "temp" in str(e))
    assert len(temps.exceptions) == 2 and len(rest.exceptions) == 2
assert count_errors(VITALS + bad) == 4
```""")
def _():
    from amerimed import VITALS

    LIMITS = {"systolic": (70, 250), "temp_f": (90, 110), "heart_rate": (30, 220)}

    def validate_batch(rows):
        errors = []
        for i, r in enumerate(rows):
            for field, (lo, hi) in LIMITS.items():
                v = r.get(field)
                if v is not None and not lo <= v <= hi:
                    errors.append(ValueError(f"row {i}: {field} {v} outside {lo}..{hi}"))
        if errors:
            raise ExceptionGroup("vitals batch", errors)

    def count_errors(rows):
        found = 0
        try:
            validate_batch(rows)
        except* ValueError as eg:
            found = len(eg.exceptions)
        return found

    bad = [{**VITALS[0], "systolic": 300}, {**VITALS[1], "temp_f": 120.0},
           {**VITALS[2], "heart_rate": 10, "temp_f": 80.0}]
    validate_batch(VITALS)
    try:
        validate_batch(VITALS + bad)
        raise AssertionError
    except ExceptionGroup as eg:
        for e in eg.exceptions:
            print(e)
        assert len(eg.exceptions) == 4
        temps, rest = eg.split(lambda e: "temp" in str(e))
        assert len(temps.exceptions) == 2 and len(rest.exceptions) == 2
    assert count_errors(VITALS + bad) == 4
