import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E  # noqa: F401

T = Topic("CAP", "58 · Capstone Projects", "",
          "Each capstone is a small real system that combines many topics. Build it as a folder of modules with tests, "
          "the way you would at work: start with the data model, add one feature at a time, and keep the acceptance "
          "checks passing. The reference answers pack everything into one function so they can run in the build; "
          "your version should be split into modules.\n\n"
          "Topics used: files and CSV, JSON, validation, sqlite3 (the same DB-API as the database topics), logging, "
          "argparse, dataclasses and OOP, decorators, generators, collections, datetime and zoneinfo, asyncio, threads, "
          "HTTP, email and testing.", capstone=True)


@T.q(E, "Capstone 1: claims ETL pipeline (CSV -> validate -> SQLite -> report)", """
Build an **idempotent** nightly ETL for claims:

1. **Extract:** read `claims_feed.csv` (created by your code from CLAIMS plus 3 bad rows: a negative amount, an unknown
   payer, a second `C-5003` row with different values) with `csv.DictReader`. Within one feed the **later** row for a
   claim id wins; count the duplicates.
2. **Validate:** every row against rules (claim id pattern `C-\\d{4}`, payer in the known list, amounts >= 0,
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
```""")
def _():
    import csv
    import json
    import logging
    import re
    import sqlite3
    from pathlib import Path
    from amerimed import CLAIMS

    log = logging.getLogger("capstone.etl")
    PAYERS = {"Medicare", "Medicaid", "Aetna", "Cigna"}
    FIELDS = list(CLAIMS[0])

    def make_feed(path):
        bad = [{**CLAIMS[0], "claim_id": "C-6001", "billed": -5},
               {**CLAIMS[1], "claim_id": "C-6002", "payer": "Humana"},
               {**CLAIMS[2], "paid": 100.0, "status": "Paid"}]  # same id as C-5003: the later row wins
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(CLAIMS + bad)

    def validate(row):
        if not re.fullmatch(r"C-\d{4}", row["claim_id"]):
            return "bad claim id"
        if row["payer"] not in PAYERS:
            return f"unknown payer {row['payer']}"
        try:
            billed, paid = float(row["billed"]), float(row["paid"])
        except ValueError:
            return "amount is not a number"
        if billed < 0 or paid < 0:
            return "negative amount"
        if paid > billed:
            return "paid exceeds billed"
        if row["status"] not in ("Paid", "Denied", "Pending"):
            return f"bad status {row['status']}"
        return None

    def run_etl(feed, db, load_date):
        stats = {"read": 0, "loaded": 0, "rejected": 0, "duplicates": 0, "inserted": 0, "updated": 0, "unchanged": 0}
        good, rejects = {}, []
        with open(feed, newline="") as f:
            for row in csv.DictReader(f):
                stats["read"] += 1
                reason = validate(row)
                if reason:
                    rejects.append({**row, "reason": reason})
                    continue
                billed, paid = float(row["billed"]), float(row["paid"])
                stats["duplicates"] += row["claim_id"] in good
                good[row["claim_id"]] = (row["claim_id"], int(row["encounter_id"]), row["payer"], billed, paid,
                                         row["status"], round(billed - paid, 2), load_date)  # later row wins
        log.info("extracted %d rows, %d rejected", stats["read"], len(rejects))
        with open("rejects.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS + ["reason"])
            w.writeheader()
            w.writerows(rejects)
        conn = sqlite3.connect(db)
        conn.execute("""CREATE TABLE IF NOT EXISTS claims (claim_id TEXT PRIMARY KEY, encounter_id INT, payer TEXT,
                        billed REAL, paid REAL, status TEXT, patient_share REAL, load_date TEXT)""")
        with conn:  # one transaction
            for rec in good.values():
                before = conn.execute("SELECT * FROM claims WHERE claim_id = ?", (rec[0],)).fetchone()
                conn.execute("""INSERT INTO claims VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                                ON CONFLICT (claim_id) DO UPDATE SET encounter_id = excluded.encounter_id,
                                payer = excluded.payer, billed = excluded.billed, paid = excluded.paid,
                                status = excluded.status, patient_share = excluded.patient_share,
                                load_date = excluded.load_date""", rec)
                if before is None:
                    stats["inserted"] += 1
                elif tuple(before) != rec:
                    stats["updated"] += 1
                else:
                    stats["unchanged"] += 1
        stats["loaded"], stats["rejected"] = len(good), len(rejects)
        totals = {p: {"claims": n, "billed": b, "paid": pd} for p, n, b, pd in conn.execute(
            "SELECT payer, COUNT(*), SUM(billed), SUM(paid) FROM claims GROUP BY payer ORDER BY payer")}
        conn.close()
        Path("etl_report.json").write_text(json.dumps({**stats, "totals": totals}, indent=2))
        log.info("loaded %d rows: %s", len(good), stats)
        return stats

    make_feed("claims_feed.csv")
    first = run_etl("claims_feed.csv", "warehouse.db", load_date="2024-04-01")
    second = run_etl("claims_feed.csv", "warehouse.db", load_date="2024-04-01")
    print(first)
    print(second)
    assert first["read"] == 11 and first["rejected"] == 2 and first["duplicates"] == 1 and first["inserted"] == 8
    assert second["inserted"] == 0 and second["updated"] == 0 and second["unchanged"] == 8
    report = json.loads(Path("etl_report.json").read_text())
    assert report["totals"]["Aetna"]["billed"] == 6530.0 and len(list(csv.DictReader(open("rejects.csv")))) == 2


@T.q(E, "Capstone 2: patient REST API and client (HTTP server, validation, tests)", """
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
```""")
def _():
    import contextlib
    import json
    import re
    import sqlite3
    import threading
    import urllib.error
    import urllib.request
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import parse_qs, urlparse
    from amerimed import PATIENTS

    FIELDS = ["patient_id", "name", "state", "email"]

    def validate(data, partial=False):
        errors = []
        if not partial or "name" in data:
            if not isinstance(data.get("name"), str) or not data["name"].strip():
                errors.append("name is required")
        if not partial or "state" in data:
            if not re.fullmatch(r"[A-Z]{2}", str(data.get("state", ""))):
                errors.append("state must be 2 capital letters")
        if data.get("email") is not None and not re.fullmatch(r"[^@\s]+@[^@\s]+\.\w+", str(data["email"])):
            errors.append("email is not valid")
        unknown = set(data) - set(FIELDS[1:])
        if unknown:
            errors.append(f"unknown fields {sorted(unknown)}")
        return errors

    def make_server():
        db = sqlite3.connect(":memory:", check_same_thread=False)
        lock = threading.Lock()
        db.execute("CREATE TABLE patients (patient_id INTEGER PRIMARY KEY, name TEXT, state TEXT, email TEXT)")
        db.executemany("INSERT INTO patients VALUES (?, ?, ?, ?)", [tuple(p[f] for f in FIELDS) for p in PATIENTS])

        def row(pid):
            r = db.execute("SELECT * FROM patients WHERE patient_id = ?", (pid,)).fetchone()
            return dict(zip(FIELDS, r)) if r else None

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def reply(self, status, body=None, headers=None):
                data = b"" if body is None else json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                for k, v in (headers or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(data)

            def body(self):
                try:
                    return json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
                except json.JSONDecodeError:
                    return None

            def route(self):
                url = urlparse(self.path)
                m = re.fullmatch(r"/patients(?:/(\d+))?", url.path)
                return m, {k: v[0] for k, v in parse_qs(url.query).items()}

            def do_GET(self):
                m, q = self.route()
                if not m:
                    return self.reply(404, {"error": "not found"})
                with lock:
                    if m[1]:
                        p = row(int(m[1]))
                        return self.reply(200, p) if p else self.reply(404, {"error": "patient not found"})
                    sql, params = "SELECT * FROM patients", []
                    if "state" in q:
                        sql, params = sql + " WHERE state = ?", [q["state"]]
                    rows = [dict(zip(FIELDS, r)) for r in db.execute(sql + " ORDER BY patient_id", params)]
                self.reply(200, rows)

            def do_POST(self):
                m, _ = self.route()
                if not m or m[1]:
                    return self.reply(404, {"error": "not found"})
                data = self.body()
                errors = ["body must be a JSON object"] if not isinstance(data, dict) else validate(data)
                if errors:
                    return self.reply(422, {"error": "; ".join(errors)})
                with lock, db:
                    cur = db.execute("INSERT INTO patients (name, state, email) VALUES (?, ?, ?)",
                                     (data["name"], data["state"], data.get("email")))
                    p = row(cur.lastrowid)
                self.reply(201, p, {"Location": f"/patients/{p['patient_id']}"})

            def do_PATCH(self):
                m, _ = self.route()
                if not m or not m[1]:
                    return self.reply(404, {"error": "not found"})
                data = self.body()
                errors = ["body must be a JSON object"] if not isinstance(data, dict) else validate(data, True)
                if errors:
                    return self.reply(422, {"error": "; ".join(errors)})
                with lock, db:
                    if not row(int(m[1])):
                        return self.reply(404, {"error": "patient not found"})
                    for k, v in data.items():
                        db.execute(f"UPDATE patients SET {k} = ? WHERE patient_id = ?", (v, int(m[1])))
                    p = row(int(m[1]))
                self.reply(200, p)

            def do_DELETE(self):
                m, _ = self.route()
                if not m or not m[1]:
                    return self.reply(404, {"error": "not found"})
                with lock, db:
                    cur = db.execute("DELETE FROM patients WHERE patient_id = ?", (int(m[1]),))
                self.reply(204) if cur.rowcount else self.reply(404, {"error": "patient not found"})

        return ThreadingHTTPServer(("127.0.0.1", 0), Handler)

    class ApiError(Exception):
        def __init__(self, status, message):
            super().__init__(f"HTTP {status}: {message}")
            self.status, self.message = status, message

    class PatientsClient:
        def __init__(self, base_url):
            self.base = base_url

        def _call(self, method, path, body=None):
            data = json.dumps(body).encode() if body is not None else None
            req = urllib.request.Request(self.base + path, data=data, method=method,
                                         headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=5) as r:
                    raw = r.read()
                    return json.loads(raw) if raw else None
            except urllib.error.HTTPError as e:
                raise ApiError(e.code, json.loads(e.read() or b"{}").get("error", "")) from None

        def list(self, state=None):
            return self._call("GET", "/patients" + (f"?state={state}" if state else ""))

        def get(self, pid):
            return self._call("GET", f"/patients/{pid}")

        def create(self, data):
            return self._call("POST", "/patients", data)

        def update(self, pid, data):
            return self._call("PATCH", f"/patients/{pid}", data)

        def delete(self, pid):
            return self._call("DELETE", f"/patients/{pid}")

    @contextlib.contextmanager
    def running_api():
        server = make_server()
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield PatientsClient(f"http://127.0.0.1:{server.server_address[1]}")
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    with running_api() as client:
        assert [p["patient_id"] for p in client.list(state="TX")] == [101, 105]
        new = client.create({"name": "Grace Hopper", "state": "NY", "email": "grace@example.com"})
        print("created:", new)
        assert new["patient_id"] == 109 and client.get(109)["name"] == "Grace Hopper"
        assert client.update(109, {"state": "VA"})["state"] == "VA"
        for call, status in ((lambda: client.get(999), 404), (lambda: client.create({"state": "Texas"}), 422),
                             (lambda: client.update(101, {"email": "nope"}), 422)):
            try:
                call()
                raise AssertionError
            except ApiError as e:
                print("ApiError:", e)
                assert e.status == status
        client.delete(109)
        assert len(client.list()) == 8


@T.q(E, "Capstone 3: async eligibility checker CLI (argparse + asyncio + CSV)", """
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
```""")
def _():
    import argparse
    import asyncio
    import csv
    from amerimed import PATIENTS

    DELAYS = {"Medicare": 0.02, "Medicaid": 0.02, "Aetna": 0.04, "Cigna": 0.03}

    def write_patients_csv(path):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["patient_id", "name", "state", "insurance"], extrasaction="ignore")
            w.writeheader()
            w.writerows(PATIENTS)

    async def payer_api(patient):
        if patient["insurance"] == "Cigna" and patient["patient_id"] == "107":
            await asyncio.sleep(10)  # never answers in time
        await asyncio.sleep(DELAYS[patient["insurance"]])
        return "active"

    async def check(patient, sem, timeout):
        if patient["insurance"] == "Self-Pay":
            return {**patient, "status": "not_insured", "attempts": 0}
        attempts = 0
        async with sem:
            for _ in range(2):  # one retry on timeout
                attempts += 1
                try:
                    status = await asyncio.wait_for(payer_api(patient), timeout)
                    return {**patient, "status": status, "attempts": attempts}
                except TimeoutError:
                    continue
        return {**patient, "status": "timeout", "attempts": attempts}

    async def run_all(patients, concurrency, timeout):
        sem = asyncio.Semaphore(concurrency)
        return await asyncio.gather(*(check(p, sem, timeout) for p in patients))

    def concurrency_type(text):
        n = int(text)
        if not 1 <= n <= 20:
            raise argparse.ArgumentTypeError("concurrency must be 1-20")
        return n

    def main(argv=None):
        ap = argparse.ArgumentParser(prog="eligibility")
        ap.add_argument("--input", required=True)
        ap.add_argument("--output", required=True)
        ap.add_argument("--concurrency", type=concurrency_type, default=5)
        ap.add_argument("--timeout", type=float, default=1.0)
        ap.add_argument("--only-state", action="append", type=str.upper)
        args = ap.parse_args(argv)
        with open(args.input, newline="") as f:
            patients = [p for p in csv.DictReader(f) if not args.only_state or p["state"] in args.only_state]
        results = asyncio.run(run_all(patients, args.concurrency, args.timeout))
        results.sort(key=lambda r: int(r["patient_id"]))
        with open(args.output, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["patient_id", "name", "payer", "status", "attempts"])
            w.writeheader()
            for r in results:
                w.writerow({"patient_id": r["patient_id"], "name": r["name"], "payer": r["insurance"],
                            "status": r["status"], "attempts": r["attempts"]})
        failed = [r for r in results if r["status"] == "timeout"]
        print(f"checked {len(results)} patients, {len(failed)} failed")
        return 2 if failed else 0

    write_patients_csv("patients.csv")
    code = main(["--input", "patients.csv", "--output", "results.csv", "--concurrency", "3", "--timeout", "0.1"])
    rows = list(csv.DictReader(open("results.csv")))
    for r in rows:
        print(r)
    assert code == 2 and [r["patient_id"] for r in rows] == [str(i) for i in range(101, 109)]
    assert {r["patient_id"]: r["status"] for r in rows}["107"] == "timeout" and rows[7]["status"] == "not_insured"
    assert {r["patient_id"]: r["attempts"] for r in rows}["107"] == "2"
    assert main(["--input", "patients.csv", "--output", "tx.csv", "--only-state", "TX"]) == 0
    assert len(list(csv.DictReader(open("tx.csv")))) == 2


@T.q(E, "Capstone 4: event-sourced patient ledger (OOP, JSON Lines, undo, tests)", """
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
```""")
def _():
    import json
    import logging
    from dataclasses import asdict, dataclass
    from decimal import Decimal
    from pathlib import Path

    log = logging.getLogger("capstone.ledger")

    class LedgerError(Exception):
        pass

    @dataclass(frozen=True)
    class Event:
        id: str
        pid: int
        at: str
        amount: Decimal

    @dataclass(frozen=True)
    class Charged(Event):
        pass

    @dataclass(frozen=True)
    class Paid(Event):
        pass

    @dataclass(frozen=True)
    class Adjusted(Event):
        pass

    @dataclass(frozen=True)
    class Reversed(Event):
        target: str = ""

    TYPES = {c.__name__: c for c in (Charged, Paid, Adjusted, Reversed)}
    SIGN = {"Charged": 1, "Paid": -1, "Adjusted": -1}

    class Ledger:
        def __init__(self, path):
            self.path, self.events, self.skipped = Path(path), [], 0

        @classmethod
        def load(cls, path):
            led = cls(path)
            if led.path.exists():
                for n, line in enumerate(led.path.read_text().splitlines(), 1):
                    try:
                        d = json.loads(line)
                        kind = TYPES[d.pop("type")]
                        led.events.append(kind(**{**d, "amount": Decimal(d["amount"])}))
                    except (json.JSONDecodeError, KeyError, TypeError) as e:
                        led.skipped += 1
                        log.warning("skipping unreadable line %d: %s", n, e)
            return led

        def _append(self, event):
            self.events.append(event)
            with self.path.open("a") as f:
                f.write(json.dumps({"type": type(event).__name__, **asdict(event)}, default=str) + "\n")
            return event

        def _next_id(self):
            return f"e{len(self.events) + self.skipped + 1}"

        def _effects(self, pid, as_of=None):
            reversed_ids = {e.target for e in self.events if isinstance(e, Reversed)
                            and (as_of is None or e.at <= as_of)}
            for e in self.events:
                if e.pid != pid or isinstance(e, Reversed) or (as_of and e.at > as_of):
                    continue
                yield e, Decimal(0) if e.id in reversed_ids else SIGN[type(e).__name__] * e.amount

        def balance(self, pid, as_of=None):
            return sum((delta for _, delta in self._effects(pid, as_of)), Decimal("0.00"))

        def statement(self, pid):
            running, out = Decimal("0.00"), []
            for e, delta in self._effects(pid):
                running += delta
                out.append((e, running))
            return out

        def _amount(self, amount):
            amount = Decimal(str(amount))
            if amount <= 0:
                raise LedgerError("amount must be positive")
            return amount.quantize(Decimal("0.01"))

        def charge(self, pid, amount, at):
            return self._append(Charged(self._next_id(), pid, at, self._amount(amount)))

        def pay(self, pid, amount, at):
            amount = self._amount(amount)
            if amount > self.balance(pid):
                raise LedgerError(f"payment {amount} exceeds balance {self.balance(pid)}")
            return self._append(Paid(self._next_id(), pid, at, amount))

        def adjust(self, pid, amount, at):
            return self._append(Adjusted(self._next_id(), pid, at, self._amount(amount)))

        def reverse(self, event_id, at):
            target = next((e for e in self.events if e.id == event_id), None)
            if target is None or any(isinstance(e, Reversed) and e.target == event_id for e in self.events):
                raise LedgerError(f"{event_id} cannot be reversed")
            return self._append(Reversed(self._next_id(), target.pid, at, target.amount, event_id))

    def build_ledger(path):
        Path(path).unlink(missing_ok=True)
        led = Ledger.load(path)
        led.charge(101, "180.00", "2024-01-05")
        led.pay(101, "144.00", "2024-02-01")
        led.charge(101, "320.00", "2024-02-02")
        led.pay(101, "256.00", "2024-03-10")
        led.charge(101, "50.00", "2024-03-11")
        led.reverse("e5", "2024-03-12")
        return led

    led = build_ledger("ledger.jsonl")
    print([(e.id, type(e).__name__, str(b)) for e, b in led.statement(101)])
    assert led.balance(101) == Decimal("100.00") and led.balance(101, as_of="2024-02-01") == Decimal("36.00")
    assert [str(b) for _, b in led.statement(101)] == ["180.00", "36.00", "356.00", "100.00", "100.00"]
    for bad in (lambda: led.pay(101, "500.00", "2024-03-01"), lambda: led.reverse("e5", "2024-03-02"),
                lambda: led.charge(101, "-1", "2024-03-03")):
        try:
            bad()
            raise AssertionError
        except LedgerError as e:
            print("LedgerError:", e)
    with open("ledger.jsonl", "a") as f:
        f.write('{"type": "Paid", "id": "e9", "pid": 101, "am')
    again = Ledger.load("ledger.jsonl")
    assert again.balance(101) == led.balance(101) and again.skipped == 1


@T.q(E, "Capstone 5: multi-site appointment scheduler (datetime, zoneinfo, conflicts)", """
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
```""")
def _():
    from datetime import date, datetime, time, timedelta, timezone
    from zoneinfo import ZoneInfo
    from amerimed import PATIENTS

    STATE_TZ = {"NY": "America/New_York", "FL": "America/New_York", "TX": "America/Chicago",
                "IL": "America/Chicago", "CA": "America/Los_Angeles"}
    PROVIDERS = {"kim": {"zone": "America/Chicago", "days": range(0, 5), "start": time(8), "end": time(16)},
                 "reed": {"zone": "America/New_York", "days": range(0, 5), "start": time(9), "end": time(17)}}
    PATIENT_ZONE = {p["patient_id"]: STATE_TZ[p["state"]] for p in PATIENTS}

    class BookingError(Exception):
        pass

    def fmt(dt_, zone):
        local = dt_.astimezone(ZoneInfo(zone))
        return local.strftime("%Y-%m-%d %H:%M ") + local.tzname()

    class Scheduler:
        def __init__(self, now):
            self.now, self.bookings = now, []

        def book(self, provider, patient, local_start, minutes):
            pzone = PATIENT_ZONE[patient]
            start = datetime.strptime(local_start, "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo(pzone))
            start_utc = start.astimezone(timezone.utc)
            end_utc = start_utc + timedelta(minutes=minutes)
            prov = PROVIDERS[provider]
            ps, pe = start_utc.astimezone(ZoneInfo(prov["zone"])), end_utc.astimezone(ZoneInfo(prov["zone"]))
            if start.minute % 15:
                raise BookingError("start must be on a 15-minute boundary")
            if start_utc <= self.now:
                raise BookingError("slot is in the past")
            if ps.weekday() not in prov["days"] or ps.time() < prov["start"] or pe.time() > prov["end"] \
                    or pe.date() != ps.date():
                raise BookingError(f"outside {provider}'s working hours ({ps:%a %H:%M} provider time)")
            for b in self.bookings:
                if b["start"] < end_utc and start_utc < b["end"]:
                    if b["provider"] == provider:
                        raise BookingError(f"provider {provider} is busy then")
                    if b["patient"] == patient:
                        raise BookingError(f"patient {patient} already has a booking then")
            booking = {"provider": provider, "patient": patient, "start": start_utc, "end": end_utc}
            self.bookings.append(booking)
            return {"utc": start_utc.strftime("%Y-%m-%d %H:%M UTC"), "provider_local": fmt(start_utc, prov["zone"]),
                    "patient_local": fmt(start_utc, pzone)}

        def free_slots(self, provider, day, minutes):
            prov = PROVIDERS[provider]
            z = ZoneInfo(prov["zone"])
            d = date.fromisoformat(day)
            t = datetime.combine(d, prov["start"], z)
            end = datetime.combine(d, prov["end"], z)
            out = []
            while t + timedelta(minutes=minutes) <= end:
                tu, eu = t.astimezone(timezone.utc), (t + timedelta(minutes=minutes)).astimezone(timezone.utc)
                if not any(b["provider"] == provider and b["start"] < eu and tu < b["end"] for b in self.bookings):
                    out.append(t.strftime("%H:%M"))
                    t += timedelta(minutes=minutes)
                else:
                    t += timedelta(minutes=15)
            return out

        def agenda(self, provider):
            for b in sorted(self.bookings, key=lambda b: b["start"]):
                if b["provider"] == provider:
                    print(f"{fmt(b['start'], PROVIDERS[provider]['zone'])}  patient {b['patient']} "
                          f"({fmt(b['start'], PATIENT_ZONE[b['patient']])} for them)")

    s = Scheduler(now=datetime(2024, 3, 1, tzinfo=timezone.utc))
    b1 = s.book("kim", 102, "2024-03-11 10:00", 30)
    print(b1)
    assert b1["provider_local"] == "2024-03-11 09:00 CDT" and b1["utc"] == "2024-03-11 14:00 UTC"
    for args, reason in ((("kim", 104, "2024-03-11 05:00", 30), "outside"),
                         (("kim", 101, "2024-03-11 09:15", 30), "provider"),
                         (("reed", 102, "2024-03-11 10:15", 30), "patient"),
                         (("kim", 101, "2024-03-11 09:40", 30), "15-minute")):
        try:
            s.book(*args)
            raise AssertionError(args)
        except BookingError as e:
            print("BookingError:", e)
            assert reason in str(e), (args, str(e))
    s.agenda("kim")
    print(s.free_slots("kim", "2024-03-11", 60))
    assert s.free_slots("kim", "2024-03-11", 60)[:3] == ["08:00", "09:30", "10:30"]


@T.q(E, "Capstone 6: data-quality monitor with alerts (config, checks, logging, email)", """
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
Path("dq.ini").write_text("[thresholds]\\nmax_errors = 0\\nmax_warnings = 3\\n[alerts]\\nto = dq@amerimed.example\\n")
sent = []
code, report = run_monitor("dq.ini", today="2024-04-15", send=sent.append)
assert code == 0 and report["checks"]["claims_paid_over_billed"]["count"] == 0 and sent == []
assert report["checks"]["encounters_unbilled_30d"]["count"] == 0 and report["checks"]["patients_no_contact"]["count"] == 0
bad_claims = CLAIMS + [dict(CLAIMS[0], paid=999.0), dict(CLAIMS[1])]
code, report = run_monitor("dq.ini", today="2024-04-15", send=sent.append, claims=bad_claims)
assert code == 2 and report["checks"]["claims_duplicate_ids"]["count"] == 4
assert len(sent) == 1 and sent[0]["To"] == "dq@amerimed.example" and "2 error checks" in sent[0]["Subject"]
```""")
def _():
    import configparser
    import json
    import logging
    import time
    from collections import Counter
    from datetime import date
    from email.message import EmailMessage
    from pathlib import Path
    from amerimed import CLAIMS, ENCOUNTERS, PATIENTS, VITALS

    log = logging.getLogger("capstone.dq")
    CHECKS = {}

    def check(table, severity="warning"):
        def register(fn):
            CHECKS[fn.__name__] = {"fn": fn, "table": table, "severity": severity}
            return fn
        return register

    @check("encounters", "error")
    def encounters_closed_no_charge(d):
        return [e["encounter_id"] for e in d["encounters"] if e["status"] == "Closed" and e["charge"] is None]

    @check("claims", "error")
    def claims_paid_over_billed(d):
        return [c["claim_id"] for c in d["claims"] if c["paid"] > c["billed"]]

    @check("claims", "error")
    def claims_duplicate_ids(d):
        counts = Counter(c["claim_id"] for c in d["claims"])
        return [c["claim_id"] for c in d["claims"] if counts[c["claim_id"]] > 1]

    @check("encounters", "warning")
    def encounters_unbilled_30d(d):
        billed = {c["encounter_id"] for c in d["claims"]}
        today = date.fromisoformat(d["today"])
        return [e["encounter_id"] for e in d["encounters"] if e["encounter_id"] not in billed
                and e["status"] == "Closed" and (today - date.fromisoformat(e["date"])).days > 30]

    @check("patients", "warning")
    def patients_no_contact(d):
        return [p["patient_id"] for p in d["patients"] if not p["phone"] and not p["email"]]

    @check("vitals", "warning")
    def vitals_out_of_range(d):
        return [(v["patient_id"], v["date"]) for v in d["vitals"] if not 60 <= v["systolic"] <= 250
                or not 90 <= v["temp_f"] <= 110 or (v["heart_rate"] is not None and not 25 <= v["heart_rate"] <= 220)]

    def run_monitor(config_path, today, send, claims=None):
        cfg = configparser.ConfigParser()
        cfg.read(config_path)
        data = {"encounters": ENCOUNTERS, "claims": claims if claims is not None else CLAIMS, "patients": PATIENTS,
                "vitals": VITALS, "today": today}
        report = {"run_date": today, "checks": {}}
        for name, spec in CHECKS.items():
            start = time.perf_counter()
            rows = spec["fn"](data)
            report["checks"][name] = {"table": spec["table"], "severity": spec["severity"], "count": len(rows),
                                      "examples": rows[:5], "ms": round((time.perf_counter() - start) * 1000, 3)}
            (log.error if rows and spec["severity"] == "error" else log.info)("%s: %d problem(s)", name, len(rows))
        failing = {sev: [n for n, r in report["checks"].items() if r["severity"] == sev and r["count"]]
                   for sev in ("error", "warning")}
        errors_over = len(failing["error"]) > cfg.getint("thresholds", "max_errors", fallback=0)
        warnings_over = len(failing["warning"]) > cfg.getint("thresholds", "max_warnings", fallback=3)
        code = 2 if errors_over else 1 if warnings_over else 0
        report["exit_code"] = code
        Path("dq_report.json").write_text(json.dumps(report, indent=2, default=str))
        if code:
            msg = EmailMessage()
            msg["From"], msg["To"] = "dq-monitor@amerimed.example", cfg.get("alerts", "to")
            msg["Subject"] = (f"[AmeriMed DQ] {today}: {len(failing['error'])} error checks, "
                              f"{len(failing['warning'])} warning checks failing")
            msg.set_content("\n".join(f"{n}: {report['checks'][n]['count']} rows, e.g. "
                                      f"{report['checks'][n]['examples']}" for n in failing["error"] + failing["warning"]))
            send(msg)
        return code, report

    Path("dq.ini").write_text("[thresholds]\nmax_errors = 0\nmax_warnings = 3\n[alerts]\nto = dq@amerimed.example\n")
    sent = []
    code, report = run_monitor("dq.ini", today="2024-04-15", send=sent.append)
    print(code, {n: r["count"] for n, r in report["checks"].items()})
    assert code == 0 and report["checks"]["claims_paid_over_billed"]["count"] == 0 and sent == []
    assert report["checks"]["encounters_unbilled_30d"]["count"] == 0 and report["checks"]["patients_no_contact"]["count"] == 0
    bad_claims = CLAIMS + [dict(CLAIMS[0], paid=999.0), dict(CLAIMS[1])]
    code, report = run_monitor("dq.ini", today="2024-04-15", send=sent.append, claims=bad_claims)
    print(code, sent[0]["Subject"])
    assert code == 2 and report["checks"]["claims_duplicate_ids"]["count"] == 4
    assert len(sent) == 1 and sent[0]["To"] == "dq@amerimed.example" and "2 error checks" in sent[0]["Subject"]
