# 52 · MySQL with PyMySQL — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/52_pymysql.md) · Source: [52_pymysql.py](52_pymysql.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
DDL = [
    """CREATE TABLE IF NOT EXISTS patients (
        patient_id INT PRIMARY KEY, name VARCHAR(100) NOT NULL, dob DATE NOT NULL, gender CHAR(1), state CHAR(2),
        region VARCHAR(20), insurance VARCHAR(30), phone VARCHAR(20), email VARCHAR(100)
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS encounters (
        encounter_id INT PRIMARY KEY, patient_id INT NOT NULL, provider_id INT NOT NULL, date DATE NOT NULL,
        type VARCHAR(20) NOT NULL, status VARCHAR(10) NOT NULL, charge DECIMAL(10, 2),
        FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS claims (
        claim_id VARCHAR(10) PRIMARY KEY, encounter_id INT NOT NULL, payer VARCHAR(30) NOT NULL,
        billed DECIMAL(10, 2) NOT NULL, paid DECIMAL(10, 2) NOT NULL DEFAULT 0, status VARCHAR(12) NOT NULL,
        FOREIGN KEY (encounter_id) REFERENCES encounters(encounter_id)
    ) ENGINE=InnoDB""",
]


def connect(**extra):
    """Open a PyMySQL connection from MYSQL_* environment variables (helper used by the answers)."""
    import os
    import pymysql
    return pymysql.connect(host=os.environ.get("MYSQL_HOST", "localhost"), port=int(os.environ.get("MYSQL_PORT", "3306")),
                           database=os.environ.get("MYSQL_DATABASE", "amerimed"), user=os.environ.get("MYSQL_USER", "root"),
                           password=os.environ["MYSQL_PASSWORD"], charset="utf8mb4", connect_timeout=5, **extra)


def _sqlite_amerimed():
    """Helper used by the Expert answers: SQLite stand-in for MySQL with the AmeriMed tables (`?` placeholders
    instead of PyMySQL's `%s`)."""
    import sqlite3
    from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
    conn = sqlite3.connect(":memory:")
    conn.executescript("""
        CREATE TABLE patients (patient_id INTEGER PRIMARY KEY, name TEXT, state TEXT, insurance TEXT, email TEXT,
                               version INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE encounters (encounter_id INTEGER PRIMARY KEY, patient_id INTEGER, date TEXT, type TEXT,
                                 status TEXT, charge REAL);
        CREATE TABLE claims (claim_id TEXT PRIMARY KEY, encounter_id INTEGER, payer TEXT, billed REAL, paid REAL,
                             status TEXT);
    """)
    conn.executemany("INSERT INTO patients (patient_id, name, state, insurance, email) VALUES (?, ?, ?, ?, ?)",
                     [(p["patient_id"], p["name"], p["state"], p["insurance"], p["email"]) for p in PATIENTS])
    conn.executemany("INSERT INTO encounters VALUES (?, ?, ?, ?, ?, ?)",
                     [(e["encounter_id"], e["patient_id"], e["date"], e["type"], e["status"], e["charge"])
                      for e in ENCOUNTERS])
    conn.executemany("INSERT INTO claims VALUES (?, ?, ?, ?, ?, ?)", [tuple(c.values()) for c in CLAIMS])
    conn.commit()
    return conn
```

## Beginner

### MY-B01 · Connecting

Connect with `pymysql.connect(...)` using environment variables and `charset="utf8mb4"`, print the server version (`conn.get_server_info()`) and close.

```python
import os
import pymysql
conn = pymysql.connect(host=os.environ.get("MYSQL_HOST", "localhost"), port=int(os.environ.get("MYSQL_PORT", "3306")),
                       database=os.environ.get("MYSQL_DATABASE", "amerimed"), user=os.environ.get("MYSQL_USER", "root"),
                       password=os.environ["MYSQL_PASSWORD"], charset="utf8mb4", connect_timeout=5)
print(conn.get_server_info())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-B02 · Connection errors

Try to connect to `127.0.0.1:1` with `connect_timeout=2` and catch `pymysql.err.OperationalError`; print its error code.

```python
import pymysql
try:
    pymysql.connect(host="127.0.0.1", port=1, user="x", password="x", connect_timeout=2)
except pymysql.err.OperationalError as e:
    print("OperationalError", e.args[0])
```

Output:

```text
OperationalError 2003
```

### MY-B03 · SELECT

Run `SELECT patient_id, name FROM patients ORDER BY patient_id` with a cursor in a `with` block and print all rows.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT patient_id, name FROM patients ORDER BY patient_id")
    for row in cur.fetchall():
        print(row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-B04 · Create tables

Create the three tables by executing each statement of the setup DDL list (PyMySQL runs one statement per `execute`).

```python
conn = connect()
with conn.cursor() as cur:
    for stmt in DDL:
        cur.execute(stmt)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-B05 · Loading the practice data

Insert PATIENTS, ENCOUNTERS and CLAIMS with `executemany` and named parameters, using `INSERT IGNORE` so re-running is safe; commit once.

```python
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
conn = connect()
with conn.cursor() as cur:
    cur.executemany("INSERT IGNORE INTO patients VALUES (%(patient_id)s, %(name)s, %(dob)s, %(gender)s, %(state)s, "
                    "%(region)s, %(insurance)s, %(phone)s, %(email)s)", PATIENTS)
    cur.executemany("INSERT IGNORE INTO encounters VALUES (%(encounter_id)s, %(patient_id)s, %(provider_id)s, %(date)s, "
                    "%(type)s, %(status)s, %(charge)s)", ENCOUNTERS)
    cur.executemany("INSERT IGNORE INTO claims VALUES (%(claim_id)s, %(encounter_id)s, %(payer)s, %(billed)s, %(paid)s, %(status)s)",
                    CLAIMS)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-B06 · Parameters

Query patients by insurance with `WHERE insurance = %s`. Show (offline) how PyMySQL escapes a dangerous value with `conn.escape`-like
`pymysql.converters.escape_string`.

```python
from pymysql.converters import escape_string
print(escape_string("Aetna' OR '1'='1"))
print("SELECT name FROM patients WHERE insurance = %s")  # always pass values as parameters: cur.execute(sql, ("Aetna",))
```

Output:

```text
Aetna\' OR \'1\'=\'1
SELECT name FROM patients WHERE insurance = %s
```

### MY-B07 · DictCursor

Use `cursorclass=pymysql.cursors.DictCursor` to get rows as dicts and print the Denied claims.

```python
import pymysql.cursors
conn = connect(cursorclass=pymysql.cursors.DictCursor)
with conn.cursor() as cur:
    cur.execute("SELECT claim_id, payer, billed FROM claims WHERE status = %s", ("Denied",))
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-B08 · Commit is required

PyMySQL does NOT autocommit by default. Insert a row without commit, reconnect, and show it isn't there; then insert with commit.

```python
c1 = connect()
with c1.cursor() as cur:
    cur.execute("INSERT INTO patients (patient_id, name, dob) VALUES (%s, %s, %s)", (120, "Temp", "2000-01-01"))
c1.close()  # closed without commit -> rolled back
c2 = connect()
with c2.cursor() as cur:
    cur.execute("SELECT COUNT(*) FROM patients WHERE patient_id = 120")
    print("after no-commit:", cur.fetchone()[0])
    cur.execute("INSERT INTO patients (patient_id, name, dob) VALUES (%s, %s, %s)", (120, "Temp", "2000-01-01"))
c2.commit()
c2.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-B09 · UPDATE / DELETE

Update the email of patient 104 and delete patient 120; print affected row counts (`cur.rowcount`).

```python
conn = connect()
with conn.cursor() as cur:
    print(cur.execute("UPDATE patients SET email = %s WHERE patient_id = %s", ("rchen@example.com", 104)))
    print(cur.execute("DELETE FROM patients WHERE patient_id = %s", (120,)))
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-B10 · lastrowid

Create a table with an AUTO_INCREMENT id (`appointments`) and use `cur.lastrowid` to get the id of an inserted appointment.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("CREATE TABLE IF NOT EXISTS appointments (id INT AUTO_INCREMENT PRIMARY KEY, patient_id INT, slot DATETIME)")
    cur.execute("INSERT INTO appointments (patient_id, slot) VALUES (%s, %s)", (101, "2024-03-07 09:00:00"))
    print(cur.lastrowid)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-B11 · Aggregates

Print total billed and paid per payer with GROUP BY.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT payer, SUM(billed), SUM(paid) FROM claims GROUP BY payer ORDER BY payer")
    for row in cur.fetchall():
        print(row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-B12 · Python types (offline)

Show how PyMySQL converts Python values to SQL literals with `pymysql.converters.escape_item` for str, int, float, None, date and Decimal.

```python
from datetime import date
from decimal import Decimal
from pymysql.converters import encoders, escape_item
for v in ("O'Brien", 101, 1250.5, None, date(1984, 3, 12), Decimal("36.00")):
    print(repr(v), "->", escape_item(v, "utf8mb4", mapping=encoders))
```

Output:

```text
"O'Brien" -> 'O\'Brien'
101 -> 101
1250.5 -> 1250.5e0
None -> NULL
datetime.date(1984, 3, 12) -> '1984-03-12'
Decimal('36.00') -> 36.00
```

### MY-B13 · Error classes (offline)

Print the PyMySQL exception hierarchy for `IntegrityError` and show it follows the DB-API (`pymysql.err.DatabaseError`).

```python
import pymysql
print([c.__name__ for c in pymysql.err.IntegrityError.__mro__[:4]], pymysql.paramstyle, pymysql.apilevel)
```

Output:

```text
['IntegrityError', 'DatabaseError', 'Error', 'MySQLError'] pyformat 2.0
```

### MY-B14 · Context managers

Use `with connect() as conn:` (closes on exit) together with `with conn.cursor() as cur:` and commit explicitly.

```python
with connect() as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM encounters WHERE status = %s", ("Open",))
        print(cur.fetchone()[0])
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-B15 · Joins

List encounters with patient names using a JOIN, ordered by date.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("""SELECT e.encounter_id, e.date, p.name FROM encounters e
                   JOIN patients p ON p.patient_id = e.patient_id ORDER BY e.date""")
    for row in cur:
        print(row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

## Intermediate

### MY-I01 · Transactions with rollback

Admit a patient: insert an encounter and its claim in one transaction; if the claim insert fails (duplicate claim id), roll back the encounter too.

```python
import pymysql
conn = connect()
try:
    with conn.cursor() as cur:
        cur.execute("INSERT INTO encounters VALUES (%s, %s, %s, %s, %s, %s, %s)", (1012, 105, 2, "2024-04-03", "Outpatient", "Open", 120))
        cur.execute("INSERT INTO claims VALUES (%s, %s, %s, %s, %s, %s)", ("C-5001", 1012, "Aetna", 120, 0, "Pending"))
    conn.commit()
except pymysql.err.IntegrityError as e:
    conn.rollback()
    print("rolled back:", e.args[0])
finally:
    conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I02 · Bulk inserts

Insert 10,000 vitals rows with `executemany` (PyMySQL batches INSERT ... VALUES into multi-row statements automatically) and time it.

```python
import random
import time
random.seed(1)
rows = [(100 + i % 8, f"2024-03-{i % 28 + 1:02d}", random.randint(100, 170)) for i in range(10_000)]
conn = connect()
with conn.cursor() as cur:
    cur.execute("CREATE TABLE IF NOT EXISTS vitals_bulk (patient_id INT, date DATE, systolic INT)")
    t = time.perf_counter()
    cur.executemany("INSERT INTO vitals_bulk (patient_id, date, systolic) VALUES (%s, %s, %s)", rows)
    conn.commit()
    print(cur.rowcount, round(time.perf_counter() - t, 2) < 30)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I03 · Upserts

Use `INSERT ... ON DUPLICATE KEY UPDATE` to upsert patient contact details.

```python
conn = connect()
with conn.cursor() as cur:
    cur.executemany("""INSERT INTO patients (patient_id, name, dob, phone, email) VALUES (%s, %s, %s, %s, %s)
                       ON DUPLICATE KEY UPDATE phone = VALUES(phone), email = VALUES(email)""",
                    [(104, "Robert Chen", "1975-01-30", "415-555-0104", "rchen@example.com"),
                     (121, "Nina Ross", "1993-05-05", "512-555-0121", "nina@example.com")])
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I04 · Streaming results

Read a large result with `pymysql.cursors.SSCursor` (unbuffered, server-side) so rows are fetched as you iterate instead of all at once.

```python
import pymysql.cursors
conn = connect(cursorclass=pymysql.cursors.SSCursor)
with conn.cursor() as cur:
    cur.execute("SELECT patient_id, systolic FROM vitals_bulk")
    total = sum(1 for _ in cur)
conn.close()
print(total)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I05 · Handling duplicates

Catch `pymysql.err.IntegrityError` for a duplicate primary key and print MySQL's error code 1062.

```python
import pymysql
conn = connect()
with conn.cursor() as cur:
    try:
        cur.execute("INSERT INTO claims VALUES (%s, %s, %s, %s, %s, %s)", ("C-5001", 1001, "Medicare", 1, 0, "Paid"))
    except pymysql.err.IntegrityError as e:
        conn.rollback()
        print("duplicate key:", e.args[0] == 1062)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I06 · Pandas

Read a query into pandas and compute the denial rate per payer.

```python
import pandas as pd
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT payer, status FROM claims")
    df = pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])
conn.close()
print(df.assign(denied=df["status"].eq("Denied")).groupby("payer")["denied"].mean().round(2))
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I07 · IN lists

Query several patient ids with an `IN (...)` clause safely by generating the right number of `%s` placeholders.

```python
ids = [101, 103, 105]
placeholders = ", ".join(["%s"] * len(ids))
conn = connect()
with conn.cursor() as cur:
    cur.execute(f"SELECT name FROM patients WHERE patient_id IN ({placeholders}) ORDER BY patient_id", ids)
    print([r[0] for r in cur.fetchall()])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I08 · Dynamic identifiers (offline)

Column/table names can't be parameters. Validate a requested sort column against an allow-list and quote it with backticks; build the SQL string and show
a rejected value.

```python
allowed = {"claim_id", "billed", "paid", "payer"}

def build(sort):
    if sort not in allowed:
        raise ValueError(f"cannot sort by {sort!r}")
    return f"SELECT claim_id, billed FROM claims ORDER BY `{sort}` DESC"

print(build("billed"))
try:
    build("billed; DROP TABLE claims")
except ValueError as e:
    print(e)
```

Output:

```text
SELECT claim_id, billed FROM claims ORDER BY `billed` DESC
cannot sort by 'billed; DROP TABLE claims'
```

### MY-I09 · Unicode

Insert and read back a patient name with accents and an emoji note using `utf8mb4` (MySQL's real UTF-8). Explain in a comment why `utf8` (utf8mb3) isn't
enough.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("CREATE TABLE IF NOT EXISTS notes (pid INT, note VARCHAR(200)) CHARACTER SET utf8mb4")
    cur.execute("INSERT INTO notes VALUES (%s, %s)", (101, "José Müller says thanks 🙏"))
    cur.execute("SELECT note FROM notes WHERE pid = 101")
    print(cur.fetchone()[0])
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I10 · Autocommit

Open a connection with `autocommit=True` for simple scripts and show each statement is committed immediately.

```python
conn = connect(autocommit=True)
with conn.cursor() as cur:
    cur.execute("UPDATE encounters SET status = 'Closed' WHERE encounter_id = %s", (1008,))
conn.close()
with connect() as conn2, conn2.cursor() as cur:
    cur.execute("SELECT status FROM encounters WHERE encounter_id = 1008")
    print(cur.fetchone()[0])
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I11 · Reconnects

Long-running jobs may lose the connection (`server has gone away`). Use `conn.ping(reconnect=True)` before work, and wrap queries in a retry on
`OperationalError`.

```python
import time
import pymysql
conn = connect()

def run(sql, params=None, attempts=3):
    for i in range(attempts):
        try:
            conn.ping(reconnect=True)
            with conn.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchall()
        except pymysql.err.OperationalError:
            time.sleep(0.5 * (i + 1))
    raise RuntimeError("database unavailable")

print(run("SELECT COUNT(*) FROM claims"))
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I12 · Testing with mocks (offline)

Unit-test a `patient_name(conn, pid)` function with a `MagicMock` connection (no server) and assert the executed SQL/parameters.

```python
from unittest.mock import MagicMock

def patient_name(conn, pid):
    with conn.cursor() as cur:
        cur.execute("SELECT name FROM patients WHERE patient_id = %s", (pid,))
        row = cur.fetchone()
        return row[0] if row else None

conn = MagicMock()
cur = conn.cursor.return_value.__enter__.return_value
cur.fetchone.return_value = ("Maria Lopez",)
print(patient_name(conn, 101), cur.execute.call_args.args[1])
cur.fetchone.return_value = None
print(patient_name(conn, 999))
```

Output:

```text
Maria Lopez (101,)
None
```

### MY-I13 · Mogrify (offline-ish)

Use `cursor.mogrify(sql, params)` to see the exact SQL PyMySQL would send (requires a connection object for escaping); explain it is for debugging only.

```python
conn = connect()
with conn.cursor() as cur:
    print(cur.mogrify("SELECT * FROM patients WHERE name = %s AND state = %s", ("O'Brien", "TX")))
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I14 · Date handling

Query encounters in a date range with Python `date` parameters and show MySQL DATE comes back as `datetime.date`.

```python
from datetime import date
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT encounter_id, date FROM encounters WHERE date >= %s AND date < %s ORDER BY date", (date(2024, 2, 1), date(2024, 3, 1)))
    rows = cur.fetchall()
conn.close()
print(rows, type(rows[0][1]).__name__)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-I15 · Stored procedures

Create a stored procedure `denied_claims_for(payer)` and call it with `cur.callproc`; read the result set.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("DROP PROCEDURE IF EXISTS denied_claims_for")
    cur.execute("""CREATE PROCEDURE denied_claims_for(IN p VARCHAR(30))
                   BEGIN SELECT claim_id, billed FROM claims WHERE payer = p AND status = 'Denied'; END""")
    cur.callproc("denied_claims_for", ("Aetna",))
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

## Advanced

### MY-A01 · Row locking for workers

Let several worker processes pick pending claims safely with `SELECT ... FOR UPDATE SKIP LOCKED` (MySQL 8) inside a transaction.

```python
conn = connect()
with conn.cursor() as cur:
    conn.begin()
    cur.execute("SELECT claim_id FROM claims WHERE status = 'Pending' ORDER BY claim_id LIMIT 1 FOR UPDATE SKIP LOCKED")
    row = cur.fetchone()
    if row:
        cur.execute("UPDATE claims SET status = 'Processing' WHERE claim_id = %s", row)
    conn.commit()
    print("claimed:", row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-A02 · Isolation levels

Set the session isolation level to READ COMMITTED for a reporting connection and REPEATABLE READ (default) for another; print each with
`SELECT @@transaction_isolation`.

```python
for level in ("READ COMMITTED", "REPEATABLE READ"):
    conn = connect()
    with conn.cursor() as cur:
        cur.execute(f"SET SESSION TRANSACTION ISOLATION LEVEL {level}")
        cur.execute("SELECT @@transaction_isolation")
        print(cur.fetchone()[0])
    conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-A03 · Deadlock retry

Wrap a transaction in a retry loop that retries on MySQL deadlock (error 1213) and lock wait timeout (1205) with backoff.

```python
import time
import pymysql

def with_retry(fn, attempts=3):
    for i in range(attempts):
        conn = connect()
        try:
            with conn.cursor() as cur:
                result = fn(cur)
            conn.commit()
            return result
        except pymysql.err.OperationalError as e:
            conn.rollback()
            if e.args[0] not in (1205, 1213):
                raise
            time.sleep(0.1 * 2 ** i)
        finally:
            conn.close()
    raise RuntimeError("gave up after deadlocks")

print(with_retry(lambda cur: cur.execute("UPDATE claims SET paid = paid WHERE payer = %s", ("Aetna",))))
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-A04 · Batch loading from CSV

Load a large CSV of claims in batches of 1,000 rows (stream the file), committing per batch and reporting progress; rows failing conversion are written to a
reject file.

```python
import csv
from amerimed import CLAIMS
with open("claims_import.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
    w.writeheader()
    for i in range(3000):
        w.writerow({**CLAIMS[i % 8], "claim_id": f"X-{i}", "billed": "bad" if i % 997 == 0 else CLAIMS[i % 8]["billed"]})
conn = connect()
batch, loaded, rejects = [], 0, []
with conn.cursor() as cur, open("claims_import.csv", newline="") as f:
    for row in csv.DictReader(f):
        try:
            batch.append((row["claim_id"], int(row["encounter_id"]), row["payer"], float(row["billed"]), float(row["paid"]), row["status"]))
        except ValueError:
            rejects.append(row["claim_id"])
            continue
        if len(batch) == 1000:
            cur.executemany("INSERT IGNORE INTO claims VALUES (%s, %s, %s, %s, %s, %s)", batch)
            conn.commit()
            loaded += len(batch)
            batch = []
    if batch:
        cur.executemany("INSERT IGNORE INTO claims VALUES (%s, %s, %s, %s, %s, %s)", batch)
        conn.commit()
        loaded += len(batch)
conn.close()
print(loaded, rejects)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-A05 · JSON columns

Store patient preferences in a MySQL `JSON` column and query a nested value with `JSON_EXTRACT` / `->>`.

```python
import json
conn = connect()
with conn.cursor() as cur:
    cur.execute("CREATE TABLE IF NOT EXISTS prefs (pid INT PRIMARY KEY, doc JSON)")
    cur.execute("REPLACE INTO prefs VALUES (%s, %s)", (101, json.dumps({"contact": {"channel": "sms", "time": "evening"}, "lang": "es"})))
    cur.execute("SELECT doc->>'$.contact.channel', doc->>'$.lang' FROM prefs WHERE pid = 101")
    print(cur.fetchone())
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-A06 · Window functions

Use MySQL 8 window functions from Python: rank claims by billed within each payer and compute each claim's share of the payer total.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("""SELECT claim_id, payer, billed,
                          RANK() OVER (PARTITION BY payer ORDER BY billed DESC) AS rnk,
                          ROUND(billed / SUM(billed) OVER (PARTITION BY payer), 3) AS share
                   FROM claims ORDER BY payer, rnk""")
    for row in cur.fetchall():
        print(row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-A07 · Repository with type mapping

Implement a `PatientRepository` returning dataclasses, with `find(**filters)` that builds a WHERE clause from allowed columns and parameters.

```python
from dataclasses import dataclass
from datetime import date

@dataclass
class Patient:
    patient_id: int
    name: str
    dob: date
    state: str
    insurance: str

class PatientRepository:
    ALLOWED = {"state", "insurance", "gender", "region"}

    def __init__(self, conn):
        self.conn = conn

    def find(self, **filters):
        bad = set(filters) - self.ALLOWED
        if bad:
            raise ValueError(f"unknown filters {bad}")
        where = " AND ".join(f"`{k}` = %s" for k in filters) or "1=1"
        with self.conn.cursor() as cur:
            cur.execute(f"SELECT patient_id, name, dob, state, insurance FROM patients WHERE {where} ORDER BY patient_id",
                        tuple(filters.values()))
            return [Patient(*r) for r in cur.fetchall()]

conn = connect()
print(PatientRepository(conn).find(state="TX", insurance="Aetna"))
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-A08 · Testing against SQLite (offline)

Make data-access code portable between MySQL and SQLite for tests by abstracting the placeholder style; run the same `denied_total` function against an
in-memory SQLite database with converted placeholders.

```python
import sqlite3
from amerimed import CLAIMS

def denied_total(conn, payer, placeholder="%s"):
    cur = conn.cursor()
    cur.execute(f"SELECT COALESCE(SUM(billed), 0) FROM claims WHERE status = 'Denied' AND payer = {placeholder}", (payer,))
    return cur.fetchone()[0]

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE claims (claim_id TEXT, encounter_id INT, payer TEXT, billed REAL, paid REAL, status TEXT)")
con.executemany("INSERT INTO claims VALUES (:claim_id, :encounter_id, :payer, :billed, :paid, :status)", CLAIMS)
print(denied_total(con, "Cigna", placeholder="?"), denied_total(con, "Aetna", placeholder="?"))
```

Output:

```text
1250.5 980.0
```

### MY-A09 · Generated SQL (offline)

Write `insert_sql(table, row, upsert_keys=())` that generates a parameterised MySQL INSERT (optionally with ON DUPLICATE KEY UPDATE for non-key columns)
from a dict, quoting identifiers with backticks after validating them.

```python
import re

def ident(name):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise ValueError(f"bad identifier {name!r}")
    return f"`{name}`"

def insert_sql(table, row, upsert_keys=()):
    cols = list(row)
    sql = f"INSERT INTO {ident(table)} ({', '.join(map(ident, cols))}) VALUES ({', '.join(['%s'] * len(cols))})"
    updates = [c for c in cols if c not in upsert_keys]
    if upsert_keys and updates:
        sql += " ON DUPLICATE KEY UPDATE " + ", ".join(f"{ident(c)} = VALUES({ident(c)})" for c in updates)
    return sql, tuple(row.values())

print(insert_sql("patients", {"patient_id": 104, "email": "rchen@example.com"}, upsert_keys=("patient_id",)))
```

Output:

```text
('INSERT INTO `patients` (`patient_id`, `email`) VALUES (%s, %s) ON DUPLICATE KEY UPDATE `email` = VALUES(`email`)', (104, 'rchen@example.com'))
```

### MY-A10 · Connection settings

Configure a connection for a reporting job: read timeout, write timeout, `init_command` to set the session time zone to UTC and `sql_mode` to STRICT.
Verify with a query.

```python
conn = connect(read_timeout=30, write_timeout=30,
               init_command="SET time_zone = '+00:00', SESSION sql_mode = 'STRICT_TRANS_TABLES,NO_ZERO_DATE'")
with conn.cursor() as cur:
    cur.execute("SELECT @@session.time_zone, @@session.sql_mode")
    print(cur.fetchone())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-A11 · Strict mode errors

Show the effect of STRICT mode: inserting a too-long state code or an invalid date raises an error instead of silently truncating. Catch
`pymysql.err.DataError`.

```python
import pymysql
conn = connect(init_command="SET SESSION sql_mode = 'STRICT_TRANS_TABLES'")
with conn.cursor() as cur:
    for values in ((130, "Bad State", "2000-01-01", "TEXAS"), (131, "Bad Date", "2000-02-30", "TX")):
        try:
            cur.execute("INSERT INTO patients (patient_id, name, dob, state) VALUES (%s, %s, %s, %s)", values)
        except (pymysql.err.DataError, pymysql.err.OperationalError) as e:
            print(values[1], "->", e.args[0])
conn.rollback()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-A12 · Change audit with triggers

Create a MySQL trigger that writes old/new claim status to `claims_audit` on update, update a claim from Python, and read the audit rows.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("CREATE TABLE IF NOT EXISTS claims_audit (claim_id VARCHAR(10), old_status VARCHAR(12), new_status VARCHAR(12), "
                "changed_at DATETIME DEFAULT CURRENT_TIMESTAMP)")
    cur.execute("DROP TRIGGER IF EXISTS trg_claims_status")
    cur.execute("""CREATE TRIGGER trg_claims_status AFTER UPDATE ON claims FOR EACH ROW
                   BEGIN IF OLD.status <> NEW.status THEN
                     INSERT INTO claims_audit (claim_id, old_status, new_status) VALUES (OLD.claim_id, OLD.status, NEW.status);
                   END IF; END""")
    cur.execute("UPDATE claims SET status = 'Paid', paid = billed WHERE claim_id = %s", ("C-5005",))
    conn.commit()
    cur.execute("SELECT claim_id, old_status, new_status FROM claims_audit ORDER BY changed_at DESC LIMIT 1")
    print(cur.fetchone())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-A13 · Comparing MySQL drivers (offline)

Compare PyMySQL and mysql-connector-python at the API level without a server: print each module's `paramstyle`, `apilevel`, and whether both expose
`IntegrityError`, so code written to the DB-API works with either.

```python
import mysql.connector
import pymysql
for mod in (pymysql, mysql.connector):
    print(mod.__name__, mod.paramstyle, mod.apilevel, hasattr(mod, "IntegrityError"))
```

Output:

```text
pymysql pyformat 2.0 True
mysql.connector pyformat 2.0 True
```

### MY-A14 · Data quality checks in SQL

Run a set of data-quality queries from Python (orphan encounters, claims where paid > billed, patients without contact info) and print a report with
counts; each check is a (name, sql) pair.

```python
checks = [
    ("orphan encounters", "SELECT COUNT(*) FROM encounters e LEFT JOIN patients p USING (patient_id) WHERE p.patient_id IS NULL"),
    ("overpaid claims", "SELECT COUNT(*) FROM claims WHERE paid > billed"),
    ("no contact info", "SELECT COUNT(*) FROM patients WHERE phone IS NULL AND email IS NULL"),
    ("open encounters without charge", "SELECT COUNT(*) FROM encounters WHERE status = 'Open' AND charge IS NULL"),
]
conn = connect()
with conn.cursor() as cur:
    for name, sql in checks:
        cur.execute(sql)
        print(f"{name:32} {cur.fetchone()[0]}")
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MY-A15 · Exporting to CSV

Export a large query to CSV efficiently with an SSCursor and `csv.writer`, writing the header from `cur.description`; never hold all rows in memory.

```python
import csv
import pymysql.cursors
conn = connect(cursorclass=pymysql.cursors.SSCursor)
with conn.cursor() as cur, open("encounters_export.csv", "w", newline="") as f:
    cur.execute("SELECT * FROM encounters ORDER BY encounter_id")
    w = csv.writer(f)
    w.writerow([d[0] for d in cur.description])
    for row in cur:
        w.writerow(row)
conn.close()
print(open("encounters_export.csv").readline().strip())
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

## Expert

### MY-E01 · Updates (optimistic locking with a version column)

Two front-desk clerks edit the same patient at the same time; the second save must **not** silently overwrite the
first. Add optimistic locking: every row has a `version` column; `save_patient(conn, pid, changes, expected_version)`
runs `UPDATE patients SET ..., version = version + 1 WHERE patient_id = %s AND version = %s` and checks
`cursor.rowcount`: 0 rows means someone else saved first, so raise `StaleWrite` with the current version. Column names in
`changes` come from a whitelist. Simulate both clerks on the SQLite stand-in (`?` placeholders).

Acceptance checks:

```python
conn = _sqlite_amerimed()
v = load(conn, 104)["version"]
save_patient(conn, 104, {"email": "rchen@example.com"}, v)            # clerk A
try:
    save_patient(conn, 104, {"state": "NV"}, v); raise AssertionError    # clerk B used the old version
except StaleWrite as e:
    assert e.current_version == v + 1
assert load(conn, 104) == {"patient_id": 104, "email": "rchen@example.com", "state": "CA", "version": 2}
```

```python
class StaleWrite(Exception):
    def __init__(self, pid, current_version):
        super().__init__(f"patient {pid} was changed by someone else (now version {current_version})")
        self.current_version = current_version

EDITABLE = {"name", "state", "insurance", "email"}

def load(conn, pid):
    row = conn.execute("SELECT patient_id, email, state, version FROM patients WHERE patient_id = ?",
                       (pid,)).fetchone()
    return dict(zip(("patient_id", "email", "state", "version"), row))

def save_patient(conn, pid, changes, expected_version, ph="?"):
    bad = set(changes) - EDITABLE
    if bad:
        raise ValueError(f"cannot edit {sorted(bad)}")
    sets = ", ".join(f"{col} = {ph}" for col in changes)
    cur = conn.execute(f"UPDATE patients SET {sets}, version = version + 1 "
                       f"WHERE patient_id = {ph} AND version = {ph}",
                       (*changes.values(), pid, expected_version))
    if cur.rowcount == 0:
        conn.rollback()
        raise StaleWrite(pid, load(conn, pid)["version"])
    conn.commit()

conn = _sqlite_amerimed()
v = load(conn, 104)["version"]
save_patient(conn, 104, {"email": "rchen@example.com"}, v)
try:
    save_patient(conn, 104, {"state": "NV"}, v)
    raise AssertionError
except StaleWrite as e:
    print("StaleWrite:", e)
    assert e.current_version == v + 1
assert load(conn, 104) == {"patient_id": 104, "email": "rchen@example.com", "state": "CA", "version": 2}
```

Output:

```text
StaleWrite: patient 104 was changed by someone else (now version 2)
```

### MY-E02 · Bulk inserts (chunked executemany with per-chunk commits and timing)

PyMySQL's `executemany` rewrites `INSERT ... VALUES (%s, ...)` into one multi-row statement, so very large batches can
exceed `max_allowed_packet`. Write `bulk_load(conn, rows, chunk=1000)` that inserts in chunks inside a transaction per
chunk, returns the number of chunks and rows, and on failure reports **which chunk** failed while keeping the earlier
chunks committed. Compare the time of 20,000 single-row inserts with commits after each row vs chunked loading.

Acceptance checks:

```python
conn = _sqlite_amerimed(); conn.execute("CREATE TABLE vitals_big (id INTEGER PRIMARY KEY, pid INT, systolic INT)")
rows = [(i, 101 + i % 8, 100 + i % 80) for i in range(20_000)]
r = bulk_load(conn, rows, chunk=5000)
assert r == {"chunks": 4, "rows": 20_000, "failed_chunk": None}
bad = rows[:3] + [(1, 0, 0)]   # duplicate primary key 1 in the second chunk
conn2 = _sqlite_amerimed(); conn2.execute("CREATE TABLE vitals_big (id INTEGER PRIMARY KEY, pid INT, systolic INT)")
r2 = bulk_load(conn2, bad, chunk=2)
assert r2["failed_chunk"] == 2 and conn2.execute("SELECT COUNT(*) FROM vitals_big").fetchone()[0] == 2
assert timing_demo()["speedup"] > 5
```

```python
import sqlite3
import time

def bulk_load(conn, rows, chunk=1000, ph="?"):
    sql = f"INSERT INTO vitals_big (id, pid, systolic) VALUES ({ph}, {ph}, {ph})"
    done = 0
    for n, start in enumerate(range(0, len(rows), chunk), 1):
        part = rows[start:start + chunk]
        try:
            with conn:  # commit this chunk, or roll it back on error
                conn.executemany(sql, part)
        except sqlite3.IntegrityError as e:
            print(f"chunk {n} failed: {e}")
            return {"chunks": n - 1, "rows": done, "failed_chunk": n}
        done += len(part)
    return {"chunks": -(-len(rows) // chunk), "rows": done, "failed_chunk": None}

def new_conn(path):
    c = sqlite3.connect(path)
    c.execute("CREATE TABLE vitals_big (id INTEGER PRIMARY KEY, pid INT, systolic INT)")
    return c

def timing_demo(n=20_000):
    rows = [(i, 101 + i % 8, 100 + i % 80) for i in range(n)]
    one = new_conn("one.db")
    t0 = time.perf_counter()
    for r in rows:
        with one:
            one.execute("INSERT INTO vitals_big VALUES (?, ?, ?)", r)
    t1 = time.perf_counter()
    bulk_load(new_conn("bulk.db"), rows, chunk=5000)
    t2 = time.perf_counter()
    return {"row_by_row_s": round(t1 - t0, 2), "chunked_s": round(t2 - t1, 3), "speedup": (t1 - t0) / (t2 - t1)}

conn = _sqlite_amerimed()
conn.execute("CREATE TABLE vitals_big (id INTEGER PRIMARY KEY, pid INT, systolic INT)")
rows = [(i, 101 + i % 8, 100 + i % 80) for i in range(20_000)]
r = bulk_load(conn, rows, chunk=5000)
assert r == {"chunks": 4, "rows": 20_000, "failed_chunk": None}
bad = rows[:3] + [(1, 0, 0)]
conn2 = _sqlite_amerimed()
conn2.execute("CREATE TABLE vitals_big (id INTEGER PRIMARY KEY, pid INT, systolic INT)")
r2 = bulk_load(conn2, bad, chunk=2)
assert r2["failed_chunk"] == 2 and conn2.execute("SELECT COUNT(*) FROM vitals_big").fetchone()[0] == 2
t = timing_demo()
print({k: round(v, 1) if k == "speedup" else v for k, v in t.items()})
assert t["speedup"] > 5
```

Output:

```text
chunk 2 failed: UNIQUE constraint failed: vitals_big.id
{'row_by_row_s': 40.97, 'chunked_s': 0.028, 'speedup': 1467.5}
```

### MY-E03 · Character sets (utf8 vs utf8mb4 and collation surprises)

MySQL's legacy `utf8` charset stores at most **3 bytes** per character, so emoji and some CJK characters fail or get
mangled; `utf8mb4` is required (and `charset="utf8mb4"` in `pymysql.connect`). Write `check_text(value)` that reports
whether a string fits `utf8mb3`, its byte length in UTF-8 and its length in characters (a `VARCHAR(n)` limit counts
characters, not bytes). Then write `fit_varchar(value, n)` that truncates safely at `n` characters **without** splitting
a combining sequence (keep `e` + combining accent together, using `unicodedata`).

Acceptance checks:

```python
assert check_text("Maria Lopez") == {"utf8mb3_ok": True, "bytes": 11, "chars": 11}
assert check_text("Zoë 😀") == {"utf8mb3_ok": False, "bytes": 9, "chars": 5}
assert fit_varchar("Jose\u0301 Garci\u0301a", 4) == "Jose\u0301"
assert fit_varchar("abc", 10) == "abc" and fit_varchar("😀😀😀", 2) == "😀😀"
```

```python
import unicodedata

def check_text(value):
    return {"utf8mb3_ok": all(len(ch.encode("utf-8")) <= 3 for ch in value),
            "bytes": len(value.encode("utf-8")), "chars": len(value)}

def fit_varchar(value, n):
    out, count = [], 0
    for ch in value:
        if unicodedata.combining(ch):  # belongs to the previous character
            if out:
                out.append(ch)
            continue
        if count == n:
            break
        out.append(ch)
        count += 1
    return "".join(out)

for s in ("Maria Lopez", "Zoë 😀", "李小龙"):
    print(repr(s), check_text(s))
assert check_text("Maria Lopez") == {"utf8mb3_ok": True, "bytes": 11, "chars": 11}
assert check_text("Zoë 😀") == {"utf8mb3_ok": False, "bytes": 9, "chars": 5}
assert fit_varchar("José García", 4) == "José"
assert fit_varchar("abc", 10) == "abc" and fit_varchar("😀😀😀", 2) == "😀😀"
```

Output:

```text
'Maria Lopez' {'utf8mb3_ok': True, 'bytes': 11, 'chars': 11}
'Zoë 😀' {'utf8mb3_ok': False, 'bytes': 9, 'chars': 5}
'李小龙' {'utf8mb3_ok': True, 'bytes': 9, 'chars': 3}
```

### MY-E04 · Cursors (DictCursor-style rows and streaming with SSCursor)

PyMySQL's default cursor buffers the **whole** result in memory; `SSCursor` streams rows from the server. Write
`stream_rows(conn, sql, params, batch=500)`, a generator that yields rows as dicts (like `DictCursor`, built from
`cursor.description`) using `fetchmany(batch)` so memory stays flat, and `export_csv(conn, path)` that streams
`encounters JOIN patients` to CSV. Count how many `fetchmany` calls were made for 10,000 rows with batch 500.

Acceptance checks:

```python
conn = _sqlite_amerimed()
rows = list(stream_rows(conn, "SELECT patient_id, name FROM patients WHERE state = ? ORDER BY patient_id", ("TX",)))
assert rows == [{"patient_id": 101, "name": "Maria Lopez"}, {"patient_id": 105, "name": "Emily Davis"}]
assert export_csv(conn, "visits.csv") == 10 and open("visits.csv").readline().strip() == "encounter_id,date,name,charge"
assert fetch_calls_for(10_000, 500) == 21
```

```python
import csv
import sqlite3

calls = {"n": 0}

def stream_rows(conn, sql, params=(), batch=500):
    cur = conn.cursor()  # with PyMySQL: conn.cursor(pymysql.cursors.SSCursor)
    cur.execute(sql, params)
    names = [d[0] for d in cur.description]
    while True:
        calls["n"] += 1
        chunk = cur.fetchmany(batch)
        if not chunk:
            break
        for row in chunk:
            yield dict(zip(names, row))
    cur.close()

def export_csv(conn, path):
    n = 0
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["encounter_id", "date", "name", "charge"])
        w.writeheader()
        for row in stream_rows(conn, "SELECT e.encounter_id, e.date, p.name, e.charge FROM encounters e "
                                     "JOIN patients p USING (patient_id) ORDER BY e.encounter_id"):
            w.writerow(row)
            n += 1
    return n

def fetch_calls_for(n, batch):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (x INT)")
    conn.executemany("INSERT INTO t VALUES (?)", ((i,) for i in range(n)))
    calls["n"] = 0
    for _ in stream_rows(conn, "SELECT x FROM t", (), batch):
        pass
    return calls["n"]

conn = _sqlite_amerimed()
rows = list(stream_rows(conn, "SELECT patient_id, name FROM patients WHERE state = ? ORDER BY patient_id", ("TX",)))
print(rows)
assert rows == [{"patient_id": 101, "name": "Maria Lopez"}, {"patient_id": 105, "name": "Emily Davis"}]
assert export_csv(conn, "visits.csv") == 10
assert open("visits.csv").readline().strip() == "encounter_id,date,name,charge"
assert fetch_calls_for(10_000, 500) == 21
```

Output:

```text
[{'patient_id': 101, 'name': 'Maria Lopez'}, {'patient_id': 105, 'name': 'Emily Davis'}]
```

### MY-E05 · Report queries (GROUP BY WITH ROLLUP and its Python equivalent)

MySQL's `GROUP BY payer, status WITH ROLLUP` adds subtotal rows (with `NULL` in the rolled-up column) and a grand total.
Write the query (as text, for MySQL), then compute the **same** result on the SQLite stand-in with `UNION ALL` of three
grouping levels, and once more in pure Python with `itertools.groupby`, and prove all give identical rows ordered
payer, status with subtotals after each payer and the grand total last.

Acceptance checks:

```python
from amerimed import CLAIMS
a, b = rollup_sql(_sqlite_amerimed()), rollup_python(CLAIMS)
assert a == b
assert a[0] == ("Aetna", "Denied", 1, 980.0) and ("Aetna", None, 3, 6530.0) in a
assert a[-1] == (None, None, 8, 19280.5)
assert MYSQL_SQL.strip().endswith("WITH ROLLUP")
```

```python
from itertools import groupby
from amerimed import CLAIMS

MYSQL_SQL = """
    SELECT payer, status, COUNT(*) AS claims, SUM(billed) AS billed
    FROM claims
    GROUP BY payer, status WITH ROLLUP
"""

def rollup_sql(conn):
    rows = conn.execute("""
        SELECT payer, status, n, total FROM (
            SELECT payer, status, COUNT(*) AS n, SUM(billed) AS total, 0 AS lvl FROM claims GROUP BY payer, status
            UNION ALL SELECT payer, NULL, COUNT(*), SUM(billed), 1 FROM claims GROUP BY payer
            UNION ALL SELECT NULL, NULL, COUNT(*), SUM(billed), 2 FROM claims)
        ORDER BY lvl = 2, payer, lvl, status
    """).fetchall()
    return [tuple(r[:4]) for r in rows]

def rollup_python(claims):
    out = []
    key = lambda c: c["payer"]  # noqa: E731
    for payer, group in groupby(sorted(claims, key=lambda c: (c["payer"], c["status"])), key=key):
        group = list(group)
        for status, g in groupby(group, key=lambda c: c["status"]):
            g = list(g)
            out.append((payer, status, len(g), sum(c["billed"] for c in g)))
        out.append((payer, None, len(group), sum(c["billed"] for c in group)))
    out.append((None, None, len(claims), sum(c["billed"] for c in claims)))
    return out

a, b = rollup_sql(_sqlite_amerimed()), rollup_python(CLAIMS)
for row in a:
    print(row)
assert a == b
assert a[0] == ("Aetna", "Denied", 1, 980.0) and ("Aetna", None, 3, 6530.0) in a
assert a[-1] == (None, None, 8, 19280.5)
assert MYSQL_SQL.strip().endswith("WITH ROLLUP")
```

Output:

```text
('Aetna', 'Denied', 1, 980.0)
('Aetna', 'Paid', 2, 5550.0)
('Aetna', None, 3, 6530.0)
('Cigna', 'Denied', 1, 1250.5)
('Cigna', None, 1, 1250.5)
('Medicaid', 'Pending', 1, 8900.0)
('Medicaid', None, 1, 8900.0)
('Medicare', 'Paid', 3, 2600.0)
('Medicare', None, 3, 2600.0)
(None, None, 8, 19280.5)
```
