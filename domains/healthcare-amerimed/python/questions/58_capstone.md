# 58 · Capstone Projects

[All topics](README.md) · [Practice data](DATA_GUIDE.md)

Each capstone is a small real system that combines many topics. Build it as a folder of modules with tests, the way you would at work: start with the data model, add one feature at a time, and keep the acceptance checks passing. The reference answers pack everything into one function so they can run in the build; your version should be split into modules.

Topics used: files and CSV, JSON, validation, sqlite3 (the same DB-API as the database topics), logging, argparse, dataclasses and OOP, decorators, generators, collections, datetime and zoneinfo, asyncio, threads, HTTP, email and testing.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### CAP-E01 · Capstone 1: claims ETL pipeline (CSV -> validate -> SQLite -> report)

Build an **idempotent** nightly ETL for claims:

1. **Extract:** read `claims_feed.csv` (created by your code from CLAIMS plus 3 bad rows: a negative amount, an unknown
   payer, a second `C-5003` row with different values) with `csv.DictReader`. Within one feed the **later** row for a
   claim id wins; count the duplicates.
2. **Validate:** every row against rules (claim id pattern `C-\d{4}`, payer in the known list, amounts >= 0,
   paid <= billed, status in Paid/Denied/Pending); bad rows go to `rejects.csv` with a `reason` column.
3. **Transform:** add `patient_share = billed - paid` (2 decimals) and `load_date`.
4. **Load:** upsert into SQLite `claims` (`INSERT ... ON CONFLICT DO UPDATE`), in **one transaction**, so running
   the job twice gives the same table.
5. **Report:** write `etl_report.json` with counts (read, loaded, rejected, inserted, updated) and totals per payer,
   and log each step with `logging`.

Acceptance checks:

```python
import csv, json
from pathlib import Path
first = run_etl("claims_feed.csv", "warehouse.db", load_date="2024-04-01")
assert first["read"] == 11 and first["rejected"] == 2 and first["duplicates"] == 1 and first["inserted"] == 8
second = run_etl("claims_feed.csv", "warehouse.db", load_date="2024-04-01")
assert second["inserted"] == 0 and second["updated"] == 0 and second["unchanged"] == 8
report = json.loads(Path("etl_report.json").read_text())
assert report["totals"]["Aetna"]["billed"] == 6530.0 and len(list(csv.DictReader(open("rejects.csv")))) == 2
```

### CAP-E02 · Capstone 2: patient REST API and client (HTTP server, validation, tests)

Build a small **patients API** with `http.server` (no frameworks) backed by SQLite, and a client library:

- `GET /patients?state=TX` (list, filtered), `GET /patients/<id>` (404 when missing), `POST /patients` (JSON body
  validated: name required, state 2 letters, email optional but valid; returns 201 with a `Location` header),
  `PATCH /patients/<id>` (partial update, 422 on invalid fields), `DELETE /patients/<id>` (204).
- Every error is JSON `{"error": "..."}` with the right status code; unknown routes return 404.
- A `PatientsClient(base_url)` built on `urllib.request` (standard library only) with methods for each endpoint that
  raises `ApiError(status, message)`.
- Run the server on a free port in a background thread for the integration test, then shut it down cleanly.

Acceptance checks:

```python
with running_api() as client:
    assert [p["patient_id"] for p in client.list(state="TX")] == [101, 105]
    new = client.create({"name": "Grace Hopper", "state": "NY", "email": "grace@example.com"})
    assert new["patient_id"] == 109 and client.get(109)["name"] == "Grace Hopper"
    assert client.update(109, {"state": "VA"})["state"] == "VA"
    for call, status in ((lambda: client.get(999), 404), (lambda: client.create({"state": "Texas"}), 422),
                         (lambda: client.update(101, {"email": "nope"}), 422)):
        try:
            call(); raise AssertionError
        except ApiError as e:
            assert e.status == status
    client.delete(109)
    assert len(client.list()) == 8
```

### CAP-E03 · Capstone 3: async eligibility checker CLI (argparse + asyncio + CSV)

Build `eligibility.py`, a command-line tool that checks insurance eligibility for many patients concurrently:

- `argparse`: `--input patients.csv`, `--output results.csv`, `--concurrency N` (1-20, default 5), `--timeout SECONDS`,
  `--only-state ST` (repeatable).
- For each patient, call an async payer API (simulate it: Medicare/Medicaid answer in 20 ms, Aetna 40 ms, Cigna times
  out for patient 107, Self-Pay is never sent and is reported as `not_insured`), with a semaphore for concurrency, a
  per-call timeout, and one retry on timeout.
- Write a results CSV (`patient_id,name,payer,status,attempts`) **sorted by patient id**, print a summary, and return
  exit code 0 when everything was checked, 2 when some calls failed.
- `main(argv)` must be testable without a terminal.

Acceptance checks:

```python
import csv
write_patients_csv("patients.csv")
code = main(["--input", "patients.csv", "--output", "results.csv", "--concurrency", "3", "--timeout", "0.1"])
rows = list(csv.DictReader(open("results.csv")))
assert code == 2 and [r["patient_id"] for r in rows] == [str(i) for i in range(101, 109)]
assert {r["patient_id"]: r["status"] for r in rows}["107"] == "timeout" and rows[7]["status"] == "not_insured"
assert {r["patient_id"]: r["attempts"] for r in rows}["107"] == "2"
assert main(["--input", "patients.csv", "--output", "tx.csv", "--only-state", "TX"]) == 0
assert len(list(csv.DictReader(open("tx.csv")))) == 2
```

### CAP-E04 · Capstone 4: event-sourced patient ledger (OOP, JSON Lines, undo, tests)

Build a patient account **ledger** that never updates balances in place:

- Events are frozen dataclasses (`Charged`, `Paid`, `Adjusted`, `Reversed(event_id)`) with an id, patient id,
  timestamp and amount (as `Decimal`), appended to a JSON Lines file (one event per line, `Decimal` stored as a string).
- `Ledger.load(path)` replays the file; `balance(pid, as_of=None)` folds the events (a `Reversed` event cancels the
  referenced event); `statement(pid)` returns the running balance after each event.
- Business rules raise `LedgerError`: payments cannot exceed the current balance, an event cannot be reversed twice,
  amounts must be positive.
- `build_ledger(path)` records for patient 101: charge 180.00 (2024-01-05), payment 144.00 (2024-02-01), charge
  320.00 (2024-02-02), payment 256.00 (2024-03-10), charge 50.00 (2024-03-11, event `e5`) and a reversal of `e5`.
- Prove that the ledger survives a restart (reload from disk gives the same balances) and that a corrupted last line
  (half-written) is ignored with a warning instead of losing the whole file.

Acceptance checks:

```python
from decimal import Decimal
led = build_ledger("ledger.jsonl")
assert led.balance(101) == Decimal("100.00") and led.balance(101, as_of="2024-02-01") == Decimal("36.00")
assert [str(b) for _, b in led.statement(101)] == ["180.00", "36.00", "356.00", "100.00", "100.00"]
for bad in (lambda: led.pay(101, "500.00", "2024-03-01"), lambda: led.reverse("e5", "2024-03-02"), lambda: led.charge(101, "-1", "2024-03-03")):
    try:
        bad(); raise AssertionError
    except LedgerError:
        pass
with open("ledger.jsonl", "a") as f:
    f.write('{"type": "Paid", "id": "e9", "pid": 101, "am')                     # crash during a write
again = Ledger.load("ledger.jsonl")
assert again.balance(101) == led.balance(101) and again.skipped == 1
```

### CAP-E05 · Capstone 5: multi-site appointment scheduler (datetime, zoneinfo, conflicts)

Build a scheduler for AmeriMed's telehealth doctors who see patients in several time zones:

- Providers have weekly working hours in **their own** zone (Dr. Kim `kim`: Mon-Fri 08:00-16:00 America/Chicago; Dr. Reed `reed`: Mon-Fri 09:00-17:00 America/New_York);
  patients book in **their** zone (from their state). Store everything in UTC.
- `book(provider, patient, local_start, minutes)` refuses a slot outside the provider's hours, overlapping another
  booking for the provider **or** the patient, in the past, or not on a 15-minute boundary; raise `BookingError`
  with the reason.
- `free_slots(provider, day, minutes)` lists free start times in the provider's zone; `agenda(provider, day)` prints
  each booking in the provider's time **and** the patient's time.
- Must work across the DST change on 2024-03-10.

Acceptance checks:

```python
from datetime import datetime, timezone
s = Scheduler(now=datetime(2024, 3, 1, tzinfo=timezone.utc))
b1 = s.book("kim", 102, "2024-03-11 10:00", 30)         # NY patient: 10:00 New York = 09:00 Chicago
assert b1["provider_local"] == "2024-03-11 09:00 CDT" and b1["utc"] == "2024-03-11 14:00 UTC"
for args, reason in ((("kim", 104, "2024-03-11 05:00", 30), "outside"), (("kim", 101, "2024-03-11 09:15", 30), "provider"),
                     (("reed", 102, "2024-03-11 10:15", 30), "patient"), (("kim", 101, "2024-03-11 09:40", 30), "15-minute")):
    try:
        s.book(*args); raise AssertionError(args)
    except BookingError as e:
        assert reason in str(e), (args, str(e))
assert s.free_slots("kim", "2024-03-11", 60)[:3] == ["08:00", "09:30", "10:30"]
```

### CAP-E06 · Capstone 6: data-quality monitor with alerts (config, checks, logging, email)

Build a nightly **data-quality monitor** for the AmeriMed tables:

- Checks are registered with a decorator (`@check("encounters", severity="error")`) and each returns a list of
  problem rows. Implement at least: missing charges on closed encounters, claims whose paid exceeds billed, encounters
  without a claim older than 30 days, patients with neither phone nor email, vitals out of physiological range, and
  duplicate claim ids.
- Thresholds and the alert recipients come from an INI file (`configparser`), e.g. `max_errors = 0`, `max_warnings = 3`.
- Run every check, time it, log results, and write a JSON report. If thresholds are exceeded, send **one** summary
  email (build it with `EmailMessage`; inject the sender so tests do not need SMTP).
- Return an exit code: 0 OK, 1 warnings over threshold, 2 errors over threshold.

Acceptance checks:

```python
from pathlib import Path
from amerimed import CLAIMS
Path("dq.ini").write_text("[thresholds]\nmax_errors = 0\nmax_warnings = 3\n[alerts]\nto = dq@amerimed.example\n")
sent = []
code, report = run_monitor("dq.ini", today="2024-04-15", send=sent.append)
assert code == 0 and report["checks"]["claims_paid_over_billed"]["count"] == 0 and sent == []
assert report["checks"]["encounters_unbilled_30d"]["count"] == 0 and report["checks"]["patients_no_contact"]["count"] == 0
bad_claims = CLAIMS + [dict(CLAIMS[0], paid=999.0), dict(CLAIMS[1])]
code, report = run_monitor("dq.ini", today="2024-04-15", send=sent.append, claims=bad_claims)
assert code == 2 and report["checks"]["claims_duplicate_ids"]["count"] == 4
assert len(sent) == 1 and sent[0]["To"] == "dq@amerimed.example" and "2 error checks" in sent[0]["Subject"]
```
