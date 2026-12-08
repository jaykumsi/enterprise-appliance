# 53 · SQL Server with pymssql — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/53_pymssql.md) · Source: [53_pymssql.py](53_pymssql.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
DDL = """IF OBJECT_ID('dbo.patients') IS NULL
CREATE TABLE dbo.patients (
    patient_id INT PRIMARY KEY, name NVARCHAR(100) NOT NULL, dob DATE NOT NULL, gender CHAR(1), state CHAR(2),
    region NVARCHAR(20), insurance NVARCHAR(30), phone VARCHAR(20), email NVARCHAR(100));
IF OBJECT_ID('dbo.encounters') IS NULL
CREATE TABLE dbo.encounters (
    encounter_id INT PRIMARY KEY, patient_id INT NOT NULL REFERENCES dbo.patients(patient_id), provider_id INT NOT NULL,
    [date] DATE NOT NULL, [type] NVARCHAR(20) NOT NULL, status NVARCHAR(10) NOT NULL, charge DECIMAL(10, 2));
IF OBJECT_ID('dbo.claims') IS NULL
CREATE TABLE dbo.claims (
    claim_id VARCHAR(10) PRIMARY KEY, encounter_id INT NOT NULL REFERENCES dbo.encounters(encounter_id),
    payer NVARCHAR(30) NOT NULL, billed DECIMAL(10, 2) NOT NULL, paid DECIMAL(10, 2) NOT NULL DEFAULT 0, status NVARCHAR(12) NOT NULL);"""


def connect(**extra):
    """Open a pymssql connection from MSSQL_* environment variables (helper used by the answers)."""
    import os
    import pymssql
    return pymssql.connect(server=os.environ.get("MSSQL_SERVER", "localhost"), port=os.environ.get("MSSQL_PORT", "1433"),
                           database=os.environ.get("MSSQL_DATABASE", "amerimed"), user=os.environ.get("MSSQL_USER", "sa"),
                           password=os.environ["MSSQL_PASSWORD"], login_timeout=5, **extra)


def _sqlite_amerimed():
    """Helper used by the Expert answers: SQLite stand-in with the AmeriMed tables (no SQL Server needed)."""
    import sqlite3
    from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
    conn = sqlite3.connect(":memory:")
    conn.executescript("""
        CREATE TABLE patients (patient_id INTEGER PRIMARY KEY, name TEXT, state TEXT, insurance TEXT, email TEXT);
        CREATE TABLE encounters (encounter_id INTEGER PRIMARY KEY, patient_id INTEGER, date TEXT, type TEXT,
                                 status TEXT, charge REAL);
        CREATE TABLE claims (claim_id TEXT PRIMARY KEY, encounter_id INTEGER, payer TEXT, billed REAL, paid REAL,
                             status TEXT);
    """)
    conn.executemany("INSERT INTO patients VALUES (?, ?, ?, ?, ?)",
                     [(p["patient_id"], p["name"], p["state"], p["insurance"], p["email"]) for p in PATIENTS])
    conn.executemany("INSERT INTO encounters VALUES (?, ?, ?, ?, ?, ?)",
                     [(e["encounter_id"], e["patient_id"], e["date"], e["type"], e["status"], e["charge"])
                      for e in ENCOUNTERS])
    conn.executemany("INSERT INTO claims VALUES (?, ?, ?, ?, ?, ?)", [tuple(c.values()) for c in CLAIMS])
    conn.commit()
    return conn
```

## Beginner

### MS-B01 · Connecting

Connect with `pymssql.connect(server=..., user=..., password=..., database=...)` from environment variables and print `SELECT @@VERSION` (first line).

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT @@VERSION")
    print(cur.fetchone()[0].splitlines()[0])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B02 · Connection errors

Connect to a closed port (`127.0.0.1:1`) with `login_timeout=2` and catch `pymssql.OperationalError` (also a `pymssql.Error`).

```python
import pymssql
try:
    pymssql.connect(server="127.0.0.1", port="1", user="x", password="x", login_timeout=2)
except pymssql.OperationalError as e:
    print("OperationalError", isinstance(e, pymssql.Error))
```

Output:

```text
OperationalError True
```

### MS-B03 · SELECT with TOP

Get the 3 most expensive encounters with `SELECT TOP 3 ... ORDER BY charge DESC`.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT TOP 3 encounter_id, charge FROM dbo.encounters ORDER BY charge DESC")
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B04 · Create tables

Create the tables with the setup DDL (one `execute` can run a T-SQL batch) and commit.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute(DDL)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B05 · Loading the practice data

Insert PATIENTS, ENCOUNTERS and CLAIMS with `executemany` and named parameters (`%(patient_id)s`); commit.

```python
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
conn = connect()
with conn.cursor() as cur:
    cur.executemany("INSERT INTO dbo.patients VALUES (%(patient_id)s, %(name)s, %(dob)s, %(gender)s, %(state)s, %(region)s, "
                    "%(insurance)s, %(phone)s, %(email)s)", PATIENTS)
    cur.executemany("INSERT INTO dbo.encounters VALUES (%(encounter_id)s, %(patient_id)s, %(provider_id)s, %(date)s, %(type)s, "
                    "%(status)s, %(charge)s)", ENCOUNTERS)
    cur.executemany("INSERT INTO dbo.claims VALUES (%(claim_id)s, %(encounter_id)s, %(payer)s, %(billed)s, %(paid)s, %(status)s)", CLAIMS)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B06 · Parameters

Query patients of one state with `WHERE state = %s` (tuple parameter) and print their names.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT name FROM dbo.patients WHERE state = %s ORDER BY name", ("TX",))
    print([r[0] for r in cur.fetchall()])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B07 · Dict rows

Use `conn.cursor(as_dict=True)` to get rows as dicts for Denied claims.

```python
conn = connect()
with conn.cursor(as_dict=True) as cur:
    cur.execute("SELECT claim_id, payer, billed FROM dbo.claims WHERE status = %s", ("Denied",))
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B08 · Square brackets

`date` and `type` are reserved-ish words in T-SQL. Query them with square brackets (`[date]`, `[type]`) and filter Emergency encounters.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT encounter_id, [date] FROM dbo.encounters WHERE [type] = %s ORDER BY [date]", ("Emergency",))
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B09 · INSERT and commit

Insert a new patient with NVARCHAR text containing accents (`José Müller`) and commit; read it back.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("INSERT INTO dbo.patients (patient_id, name, dob, state) VALUES (%s, %s, %s, %s)", (140, "José Müller", "1980-01-01", "TX"))
    conn.commit()
    cur.execute("SELECT name FROM dbo.patients WHERE patient_id = %s", (140,))
    print(cur.fetchone()[0])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B10 · UPDATE / DELETE

Update patient 104's email and delete patient 140; print `cur.rowcount` for each.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("UPDATE dbo.patients SET email = %s WHERE patient_id = %s", ("rchen@example.com", 104))
    print(cur.rowcount)
    cur.execute("DELETE FROM dbo.patients WHERE patient_id = %s", (140,))
    print(cur.rowcount)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B11 · Aggregates

Total billed and paid per payer with GROUP BY; also COUNT the claims.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT payer, COUNT(*), SUM(billed), SUM(paid) FROM dbo.claims GROUP BY payer ORDER BY payer")
    for row in cur:
        print(row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B12 · DB-API facts (offline)

Print pymssql's `paramstyle`, `apilevel` and the MRO of `pymssql.IntegrityError`.

```python
import pymssql
print(pymssql.paramstyle, pymssql.apilevel, [c.__name__ for c in pymssql.IntegrityError.__mro__[:3]])
```

Output:

```text
pyformat 2.0 ['IntegrityError', 'DatabaseError', 'Error']
```

### MS-B13 · Identity columns

Create an `appointments` table with `id INT IDENTITY(1,1)` and get the new id after an insert with `SELECT SCOPE_IDENTITY()` (or `cur.lastrowid`).

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("IF OBJECT_ID('dbo.appointments') IS NULL CREATE TABLE dbo.appointments (id INT IDENTITY(1,1) PRIMARY KEY, "
                "patient_id INT, slot DATETIME2)")
    cur.execute("INSERT INTO dbo.appointments (patient_id, slot) VALUES (%s, %s)", (101, "2024-03-07 09:00"))
    cur.execute("SELECT CAST(SCOPE_IDENTITY() AS INT)")
    print(cur.fetchone()[0], cur.lastrowid)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B14 · Closing safely

Use `with connect() as conn:` and `with conn.cursor() as cur:` so both are closed even when a query fails.

```python
with connect() as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM dbo.encounters WHERE status = %s", ("Open",))
        print(cur.fetchone()[0])
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-B15 · Mocked connection (offline)

Unit-test `open_encounters(conn)` with a `MagicMock` connection returning canned rows, and assert the SQL contained `status = %s`.

```python
from unittest.mock import MagicMock

def open_encounters(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT encounter_id FROM dbo.encounters WHERE status = %s", ("Open",))
        return [r[0] for r in cur.fetchall()]

conn = MagicMock()
cur = conn.cursor.return_value.__enter__.return_value
cur.fetchall.return_value = [(1005,), (1008,), (1010,)]
print(open_encounters(conn), "status = %s" in cur.execute.call_args.args[0])
```

Output:

```text
[1005, 1008, 1010] True
```

## Intermediate

### MS-I01 · Transactions

Create an encounter and its claim in one transaction; on error roll back both. Trigger the error with a duplicate claim id.

```python
import pymssql
conn = connect()
try:
    with conn.cursor() as cur:
        cur.execute("INSERT INTO dbo.encounters VALUES (%s, %s, %s, %s, %s, %s, %s)", (1013, 105, 2, "2024-04-04", "Outpatient", "Open", 95))
        cur.execute("INSERT INTO dbo.claims VALUES (%s, %s, %s, %s, %s, %s)", ("C-5001", 1013, "Aetna", 95, 0, "Pending"))
    conn.commit()
except pymssql.IntegrityError:
    conn.rollback()
    print("rolled back")
finally:
    conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I02 · OUTPUT clause

Use `INSERT ... OUTPUT inserted.*` to get the inserted row back, and `UPDATE ... OUTPUT deleted.status, inserted.status` to see old and new values.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("INSERT INTO dbo.claims (claim_id, encounter_id, payer, billed, status) OUTPUT inserted.claim_id, inserted.paid "
                "VALUES (%s, %s, %s, %s, %s)", ("C-6101", 1008, "Cigna", 210, "Pending"))
    print(cur.fetchone())
    cur.execute("UPDATE dbo.claims SET status = 'Paid', paid = billed OUTPUT deleted.status, inserted.status WHERE claim_id = %s",
                ("C-6101",))
    print(cur.fetchone())
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I03 · MERGE upsert

Upsert patient contacts with a T-SQL `MERGE` using a parameterised source row.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("""
        MERGE dbo.patients AS t
        USING (SELECT %s AS patient_id, %s AS name, %s AS dob, %s AS email) AS s
        ON t.patient_id = s.patient_id
        WHEN MATCHED THEN UPDATE SET email = s.email
        WHEN NOT MATCHED THEN INSERT (patient_id, name, dob, email) VALUES (s.patient_id, s.name, s.dob, s.email);""",
                (104, "Robert Chen", "1975-01-30", "rchen@example.com"))
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I04 · Stored procedures

Create a stored procedure `dbo.denied_claims @payer` and call it with `cur.callproc("dbo.denied_claims", ("Aetna",))`; print the result rows.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("CREATE OR ALTER PROCEDURE dbo.denied_claims @payer NVARCHAR(30) AS "
                "SELECT claim_id, billed FROM dbo.claims WHERE payer = @payer AND status = 'Denied'")
    conn.commit()
    cur.callproc("dbo.denied_claims", ("Aetna",))
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I05 · Pagination

Page through encounters with `ORDER BY ... OFFSET %s ROWS FETCH NEXT %s ROWS ONLY` (3 per page) until no rows come back.

```python
conn = connect()
page, size = 0, 3
with conn.cursor() as cur:
    while True:
        cur.execute("SELECT encounter_id FROM dbo.encounters ORDER BY encounter_id OFFSET %s ROWS FETCH NEXT %s ROWS ONLY",
                    (page * size, size))
        rows = cur.fetchall()
        if not rows:
            break
        print("page", page + 1, [r[0] for r in rows])
        page += 1
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I06 · Duplicate keys

Catch the duplicate-key error for an existing claim id and print SQL Server's message number (2627 for PK violations) from the exception args.

```python
import pymssql
conn = connect()
with conn.cursor() as cur:
    try:
        cur.execute("INSERT INTO dbo.claims VALUES (%s, %s, %s, %s, %s, %s)", ("C-5001", 1001, "Medicare", 1, 0, "Paid"))
    except pymssql.IntegrityError as e:
        conn.rollback()
        print(e.args[0])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I07 · Dates and DATETIME2

Insert and read a check-in time into a `DATETIME2` column from a Python `datetime`, and query encounters between two `date` parameters.

```python
from datetime import date, datetime
conn = connect()
with conn.cursor() as cur:
    cur.execute("IF OBJECT_ID('tempdb..#checkins') IS NULL CREATE TABLE #checkins (pid INT, at DATETIME2)")
    cur.execute("INSERT INTO #checkins VALUES (%s, %s)", (101, datetime(2024, 3, 1, 8, 45, 30)))
    cur.execute("SELECT at FROM #checkins")
    print(cur.fetchone()[0])
    cur.execute("SELECT encounter_id FROM dbo.encounters WHERE [date] BETWEEN %s AND %s", (date(2024, 2, 1), date(2024, 2, 29)))
    print([r[0] for r in cur.fetchall()])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I08 · Pandas

Read claims into a DataFrame and compute paid/billed per payer.

```python
import pandas as pd
conn = connect()
with conn.cursor(as_dict=True) as cur:
    cur.execute("SELECT payer, billed, paid FROM dbo.claims")
    df = pd.DataFrame(cur.fetchall())
conn.close()
sums = df.groupby("payer")[["billed", "paid"]].sum()
print((sums["paid"] / sums["billed"]).round(2))
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I09 · IN lists

Query an arbitrary list of claim ids with a generated list of `%s` placeholders.

```python
ids = ["C-5001", "C-5003", "C-5005"]
conn = connect()
with conn.cursor() as cur:
    cur.execute(f"SELECT claim_id, status FROM dbo.claims WHERE claim_id IN ({', '.join(['%s'] * len(ids))})", tuple(ids))
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I10 · Bulk insert performance

Insert 5,000 rows with `executemany` vs a single multi-row `INSERT ... VALUES (...), (...)` statement per 500 rows (SQL Server allows 1000 rows per VALUES
list); compare timings.

```python
import time
rows = [(i, f"name {i}") for i in range(5000)]
conn = connect()
with conn.cursor() as cur:
    cur.execute("IF OBJECT_ID('tempdb..#perf') IS NOT NULL DROP TABLE #perf; CREATE TABLE #perf (id INT, name NVARCHAR(50))")
    t = time.perf_counter()
    cur.executemany("INSERT INTO #perf VALUES (%s, %s)", rows)
    t_many = time.perf_counter() - t
    cur.execute("TRUNCATE TABLE #perf")
    t = time.perf_counter()
    for i in range(0, len(rows), 500):
        chunk = rows[i:i + 500]
        cur.execute("INSERT INTO #perf VALUES " + ", ".join(["(%s, %s)"] * len(chunk)), tuple(v for r in chunk for v in r))
    t_multi = time.perf_counter() - t
conn.commit()
conn.close()
print("multi-row faster:", t_multi < t_many)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I11 · Isolation levels

Set `SET TRANSACTION ISOLATION LEVEL SNAPSHOT` (if enabled) or READ COMMITTED for a report and print the session's level from `sys.dm_exec_sessions`.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
    cur.execute("SELECT transaction_isolation_level FROM sys.dm_exec_sessions WHERE session_id = @@SPID")
    print(cur.fetchone()[0])  # 2 = READ COMMITTED
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I12 · Safe identifiers (offline)

Write `quote_ident(name)` that validates an identifier and returns it in square brackets (escaping `]` as `]]`), and use it to build a sort clause.

```python
import re

def quote_ident(name):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_ ]{0,127}", name):
        raise ValueError(f"bad identifier {name!r}")
    return "[" + name.replace("]", "]]") + "]"

print(f"SELECT claim_id FROM dbo.claims ORDER BY {quote_ident('billed')} DESC")
try:
    quote_ident("billed]; DROP TABLE dbo.claims--")
except ValueError as e:
    print(e)
```

Output:

```text
SELECT claim_id FROM dbo.claims ORDER BY [billed] DESC
bad identifier 'billed]; DROP TABLE dbo.claims--'
```

### MS-I13 · Schema inspection

List the columns and data types of `dbo.claims` from `INFORMATION_SCHEMA.COLUMNS`.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = %s ORDER BY ORDINAL_POSITION",
                ("claims",))
    for row in cur:
        print(row)
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I14 · Window functions

Rank encounters by charge within each type with `ROW_NUMBER() OVER (PARTITION BY [type] ORDER BY charge DESC)` and keep the top one per type.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("""SELECT [type], encounter_id, charge FROM (
                     SELECT [type], encounter_id, charge, ROW_NUMBER() OVER (PARTITION BY [type] ORDER BY charge DESC) AS rn
                     FROM dbo.encounters WHERE charge IS NOT NULL) x WHERE rn = 1 ORDER BY [type]""")
    print(cur.fetchall())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-I15 · Generating T-SQL (offline)

Generate a parameterised T-SQL MERGE statement for any table from a key column list and a row dict (identifiers validated and bracketed), and print it.

```python
import re

def br(name):
    if not re.fullmatch(r"[A-Za-z_]\w*", name):
        raise ValueError(name)
    return f"[{name}]"

def merge_sql(table, row, keys):
    cols = list(row)
    source = ", ".join(f"%s AS {br(c)}" for c in cols)
    on = " AND ".join(f"t.{br(k)} = s.{br(k)}" for k in keys)
    updates = ", ".join(f"{br(c)} = s.{br(c)}" for c in cols if c not in keys)
    return (f"MERGE dbo.{br(table)} AS t USING (SELECT {source}) AS s ON {on} "
            f"WHEN MATCHED THEN UPDATE SET {updates} "
            f"WHEN NOT MATCHED THEN INSERT ({', '.join(map(br, cols))}) VALUES ({', '.join('s.' + br(c) for c in cols)});"), tuple(row.values())

print(merge_sql("patients", {"patient_id": 104, "email": "rchen@example.com"}, ["patient_id"]))
```

Output:

```text
('MERGE dbo.[patients] AS t USING (SELECT %s AS [patient_id], %s AS [email]) AS s ON t.[patient_id] = s.[patient_id] WHEN MATCHED THEN UPDATE SET [email] = s.[email] WHEN NOT MATCHED THEN INSERT ([patient_id], [email]) VALUES (s.[patient_id], s.[email]);', (104, 'rchen@example.com'))
```

## Advanced

### MS-A01 · Queue processing with locking hints

Let multiple workers claim pending claims safely with `UPDATE TOP (1) ... WITH (ROWLOCK, READPAST, UPDLOCK) ... OUTPUT inserted.claim_id`.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("""UPDATE TOP (1) dbo.claims WITH (ROWLOCK, READPAST, UPDLOCK)
                   SET status = 'Processing'
                   OUTPUT inserted.claim_id
                   WHERE status = 'Pending'""")
    print("claimed:", cur.fetchone())
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-A02 · Deadlock retry

Retry a transaction when SQL Server chooses it as a deadlock victim (error 1205), up to 3 times with backoff.

```python
import time
import pymssql

def with_retry(fn, attempts=3):
    for i in range(attempts):
        conn = connect()
        try:
            with conn.cursor() as cur:
                out = fn(cur)
            conn.commit()
            return out
        except pymssql.OperationalError as e:
            conn.rollback()
            if 1205 not in e.args[0:1] and "1205" not in str(e):
                raise
            time.sleep(0.1 * 2 ** i)
        finally:
            conn.close()
    raise RuntimeError("deadlocked too many times")

print(with_retry(lambda cur: cur.execute("UPDATE dbo.claims SET paid = paid WHERE payer = %s", ("Aetna",))))
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-A03 · Table-valued data via JSON

Send many rows in ONE round trip by passing a JSON array as a parameter and expanding it on the server with `OPENJSON`, inserting vitals rows.

```python
import json
from amerimed import VITALS
payload = json.dumps([{k: v[k] for k in ("patient_id", "date", "systolic", "diastolic")} for v in VITALS])
conn = connect()
with conn.cursor() as cur:
    cur.execute("IF OBJECT_ID('dbo.vitals') IS NULL CREATE TABLE dbo.vitals (patient_id INT, [date] DATE, systolic INT, diastolic INT)")
    cur.execute("""INSERT INTO dbo.vitals (patient_id, [date], systolic, diastolic)
                   SELECT patient_id, [date], systolic, diastolic
                   FROM OPENJSON(%s) WITH (patient_id INT, [date] DATE, systolic INT, diastolic INT)""", (payload,))
    print(cur.rowcount)
conn.commit()
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-A04 · Temporal history

Create a system-versioned temporal table for claims status history and query the status of a claim AS OF an earlier time from Python.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("""IF OBJECT_ID('dbo.claim_status') IS NULL
        CREATE TABLE dbo.claim_status (
            claim_id VARCHAR(10) PRIMARY KEY, status NVARCHAR(12),
            valid_from DATETIME2 GENERATED ALWAYS AS ROW START, valid_to DATETIME2 GENERATED ALWAYS AS ROW END,
            PERIOD FOR SYSTEM_TIME (valid_from, valid_to))
        WITH (SYSTEM_VERSIONING = ON (HISTORY_TABLE = dbo.claim_status_history))""")
    cur.execute("INSERT INTO dbo.claim_status (claim_id, status) VALUES (%s, %s)", ("C-5005", "Pending"))
    conn.commit()
    cur.execute("SELECT SYSUTCDATETIME()")
    before = cur.fetchone()[0]
    cur.execute("UPDATE dbo.claim_status SET status = 'Paid' WHERE claim_id = %s", ("C-5005",))
    conn.commit()
    cur.execute("SELECT status FROM dbo.claim_status FOR SYSTEM_TIME AS OF %s WHERE claim_id = %s", (before, "C-5005"))
    print(cur.fetchone())
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-A05 · Error mapping

Map SQL Server error numbers to friendly application errors (2627/2601 duplicate, 547 foreign key, 8152/2628 truncation, 1205 deadlock) in a function and
test it offline with fake exception args.

```python
messages = {2627: "duplicate record", 2601: "duplicate record", 547: "related record missing or in use",
            8152: "value too long", 2628: "value too long", 1205: "temporary conflict, please retry"}

def friendly(exc):
    number = exc.args[0] if exc.args and isinstance(exc.args[0], int) else None
    return messages.get(number, "unexpected database error")

class FakeDbError(Exception):
    pass

for n in (2627, 547, 2628, 1205, 9999):
    print(n, "->", friendly(FakeDbError(n, b"server message")))
```

Output:

```text
2627 -> duplicate record
547 -> related record missing or in use
2628 -> value too long
1205 -> temporary conflict, please retry
9999 -> unexpected database error
```

### MS-A06 · Change tracking export

Export only changed claims since the last run using a `rowversion` column: store the last exported rowversion in a state file and query rows greater than
it.

```python
import json
import os
conn = connect()
with conn.cursor() as cur:
    cur.execute("IF COL_LENGTH('dbo.claims', 'rv') IS NULL ALTER TABLE dbo.claims ADD rv ROWVERSION")
    conn.commit()
    last = bytes.fromhex(json.load(open("state.json"))["rv"]) if os.path.exists("state.json") else b"\x00" * 8
    cur.execute("SELECT claim_id, status, rv FROM dbo.claims WHERE rv > %s ORDER BY rv", (last,))
    rows = cur.fetchall()
    if rows:
        json.dump({"rv": rows[-1][2].hex()}, open("state.json", "w"))
    print(len(rows), "changed claims exported")
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-A07 · Repository and unit of work

Implement a `UnitOfWork` context manager that opens a connection, exposes repositories (`patients`, `claims`), commits on success and rolls back on any
exception.

```python
class ClaimsRepo:
    def __init__(self, cur):
        self.cur = cur

    def mark_paid(self, claim_id, amount):
        self.cur.execute("UPDATE dbo.claims SET paid = %s, status = 'Paid' WHERE claim_id = %s AND %s <= billed", (amount, claim_id, amount))
        if self.cur.rowcount != 1:
            raise ValueError(f"cannot pay {claim_id}")

class UnitOfWork:
    def __enter__(self):
        self.conn = connect()
        self.cur = self.conn.cursor()
        self.claims = ClaimsRepo(self.cur)
        return self

    def __exit__(self, exc_type, exc, tb):
        (self.conn.rollback if exc_type else self.conn.commit)()
        self.conn.close()
        return False

try:
    with UnitOfWork() as uow:
        uow.claims.mark_paid("C-5005", 8000)
        uow.claims.mark_paid("C-9999", 10)
except ValueError as e:
    print("rolled back:", e)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-A08 · Testing SQL generation (offline)

Test a function that builds a WHERE clause from optional filters (payer, status, min_billed) with pytest-style asserts on the SQL text and the parameter
tuple, for several filter combinations.

```python
def build_query(payer=None, status=None, min_billed=None):
    clauses, params = [], []
    if payer:
        clauses.append("payer = %s")
        params.append(payer)
    if status:
        clauses.append("status = %s")
        params.append(status)
    if min_billed is not None:
        clauses.append("billed >= %s")
        params.append(min_billed)
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    return "SELECT claim_id FROM dbo.claims" + where, tuple(params)

assert build_query() == ("SELECT claim_id FROM dbo.claims", ())
assert build_query(payer="Aetna") == ("SELECT claim_id FROM dbo.claims WHERE payer = %s", ("Aetna",))
assert build_query(status="Denied", min_billed=1000)[1] == ("Denied", 1000)
print("query builder tests passed", build_query(payer="Cigna", status="Denied", min_billed=0))
```

Output:

```text
query builder tests passed ('SELECT claim_id FROM dbo.claims WHERE payer = %s AND status = %s AND billed >= %s', ('Cigna', 'Denied', 0))
```

### MS-A09 · Long-running query timeouts

Protect reports with a query timeout: connect with `timeout=5` (seconds per query in pymssql) and catch the timeout error for `WAITFOR DELAY '00:00:10'`.

```python
import pymssql
conn = connect(timeout=5)
with conn.cursor() as cur:
    try:
        cur.execute("WAITFOR DELAY '00:00:10'; SELECT 1")
    except pymssql.OperationalError:
        print("query timed out")
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-A10 · Comparing pymssql and pyodbc (offline)

Print the DB-API differences between pymssql and pyodbc relevant when porting code: paramstyle (`%s` vs `?`), dict rows, and how to get column names.

```python
import pymssql
import pyodbc
print({"pymssql": pymssql.paramstyle, "pyodbc": pyodbc.paramstyle})
print("pymssql: cursor(as_dict=True) gives dicts; pyodbc: build dicts from cursor.description")
print("pyodbc drivers installed:", isinstance(pyodbc.drivers(), list))
```

Output:

```text
{'pymssql': 'pyformat', 'pyodbc': 'qmark'}
pymssql: cursor(as_dict=True) gives dicts; pyodbc: build dicts from cursor.description
pyodbc drivers installed: True
```

### MS-A11 · Data quality report

Run several data-quality checks as T-SQL queries from a list and produce a report; flag the run as failed if any check exceeds its threshold.

```python
checks = [("overpaid claims", "SELECT COUNT(*) FROM dbo.claims WHERE paid > billed", 0),
          ("encounters without claims", "SELECT COUNT(*) FROM dbo.encounters e WHERE NOT EXISTS "
                                        "(SELECT 1 FROM dbo.claims c WHERE c.encounter_id = e.encounter_id)", 5),
          ("patients missing contact", "SELECT COUNT(*) FROM dbo.patients WHERE phone IS NULL AND email IS NULL", 0)]
conn = connect()
failed = False
with conn.cursor() as cur:
    for name, sql, limit in checks:
        cur.execute(sql)
        n = cur.fetchone()[0]
        failed |= n > limit
        print(f"{name:28} {n:>4} {'FAIL' if n > limit else 'ok'}")
conn.close()
print("run failed:", failed)
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-A12 · Multiple result sets

Execute a batch that returns two result sets (patients count, encounters count) and read both with `cur.nextset()`.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT COUNT(*) FROM dbo.patients; SELECT COUNT(*) FROM dbo.encounters;")
    print(cur.fetchone()[0])
    cur.nextset()
    print(cur.fetchone()[0])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-A13 · Row-level security idea

Use `SESSION_CONTEXT` to tell SQL Server which clinic the app user belongs to (`EXEC sp_set_session_context 'clinic', 'TX'`), and a view filtering by it;
query the view from Python.

```python
conn = connect()
with conn.cursor() as cur:
    cur.execute("CREATE OR ALTER VIEW dbo.my_patients AS SELECT * FROM dbo.patients "
                "WHERE state = CAST(SESSION_CONTEXT(N'clinic') AS CHAR(2))")
    conn.commit()
    cur.execute("EXEC sp_set_session_context %s, %s", ("clinic", "TX"))
    cur.execute("SELECT name FROM dbo.my_patients ORDER BY name")
    print([r[0] for r in cur.fetchall()])
conn.close()
```

*Not executed during the build: needs a live service (database, network, mail server or similar).*

### MS-A14 · Resilient connecting (offline)

Cloud SQL Server can drop or refuse connections briefly (failovers). Write `connect_with_retry(connect_fn, attempts, base_delay, sleep)` that retries on
`pymssql.OperationalError` with exponential backoff and jitter, and test it with a fake connect function that fails twice (inject a fake `sleep`).

```python
import random
import pymssql

def connect_with_retry(connect_fn, attempts=4, base_delay=0.5, sleep=None, rng=random.Random(0)):
    waits = []
    for i in range(attempts):
        try:
            return connect_fn(), waits
        except pymssql.OperationalError:
            if i == attempts - 1:
                raise
            wait = base_delay * 2 ** i + rng.uniform(0, base_delay)
            waits.append(round(wait, 2))
            (sleep or (lambda s: None))(wait)

calls = []

def flaky_connect():
    calls.append(1)
    if len(calls) < 3:
        raise pymssql.OperationalError("login timeout")
    return "connection"

conn, waits = connect_with_retry(flaky_connect)
print(conn, len(calls), waits)
```

Output:

```text
connection 3 [0.92, 1.38]
```

### MS-A15 · Simulating with SQLite (offline)

Prototype the claims-aging query logic with SQLite in memory (load CLAIMS and ENCOUNTERS), using CASE buckets like you'd write in T-SQL, and print the
aging buckets as of 2024-04-30.

```python
import sqlite3
from amerimed import CLAIMS, ENCOUNTERS
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE encounters (encounter_id INT, date TEXT)")
con.execute("CREATE TABLE claims (claim_id TEXT, encounter_id INT, billed REAL, status TEXT)")
con.executemany("INSERT INTO encounters VALUES (:encounter_id, :date)", ENCOUNTERS)
con.executemany("INSERT INTO claims VALUES (:claim_id, :encounter_id, :billed, :status)", CLAIMS)
rows = con.execute("""
    SELECT CASE WHEN age <= 30 THEN '0-30' WHEN age <= 60 THEN '31-60' WHEN age <= 90 THEN '61-90' ELSE '90+' END AS bucket,
           ROUND(SUM(billed), 2)
    FROM (SELECT c.billed, julianday('2024-04-30') - julianday(e.date) AS age
          FROM claims c JOIN encounters e USING (encounter_id) WHERE c.status <> 'Paid')
    GROUP BY bucket ORDER BY bucket""").fetchall()
print(rows)
```

Output:

```text
[('31-60', 980.0), ('61-90', 8900.0), ('90+', 1250.5)]
```

## Expert

### MS-E01 · MERGE upserts (generating T-SQL safely)

Write `merge_sql(table, key_cols, update_cols, n_rows)` that generates a T-SQL `MERGE` statement for **many** rows in one
call: the source is a `VALUES` list with `%s` placeholders (`(%s, %s, ...), (...)`) aliased `AS src (cols...)`,
`WHEN MATCHED AND (any column differs) THEN UPDATE`, `WHEN NOT MATCHED BY TARGET THEN INSERT`, an
`OUTPUT $action, inserted.<key>` clause, and the mandatory terminating `;`. Identifiers are bracket-quoted and must be
plain names (validate). Return `(sql, flatten(rows))`-ready text. Then check the logic by applying the same rows on the
SQLite stand-in with `ON CONFLICT`.

Acceptance checks:

```python
sql = merge_sql("claims", ["claim_id"], ["paid", "status"], 2)
assert sql.startswith("MERGE [claims] AS tgt USING (VALUES (%s, %s, %s), (%s, %s, %s)) AS src ([claim_id], [paid], [status])")
assert "WHEN MATCHED AND (tgt.[paid] <> src.[paid] OR tgt.[status] <> src.[status])" in sql
assert sql.rstrip().endswith("OUTPUT $action, inserted.[claim_id];") and sql.count("%s") == 6
try:
    merge_sql("claims; DROP TABLE x", ["claim_id"], ["paid"], 1); raise AssertionError
except ValueError:
    pass
assert apply_on_sqlite([("C-5005", 8010.0, "Paid"), ("C-5010", 0.0, "Pending")]) == {"C-5005": "Paid", "C-5010": "Pending"}
```

```python
import re

def ident(name):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise ValueError(f"bad identifier {name!r}")
    return f"[{name}]"

def merge_sql(table, key_cols, update_cols, n_rows):
    cols = key_cols + update_cols
    row = "(" + ", ".join(["%s"] * len(cols)) + ")"
    on = " AND ".join(f"tgt.{ident(k)} = src.{ident(k)}" for k in key_cols)
    differs = " OR ".join(f"tgt.{ident(c)} <> src.{ident(c)}" for c in update_cols)
    sets = ", ".join(f"tgt.{ident(c)} = src.{ident(c)}" for c in update_cols)
    col_list = ", ".join(ident(c) for c in cols)
    return (f"MERGE {ident(table)} AS tgt USING (VALUES {', '.join([row] * n_rows)}) AS src ({col_list})\n"
            f"ON {on}\n"
            f"WHEN MATCHED AND ({differs}) THEN UPDATE SET {sets}\n"
            f"WHEN NOT MATCHED BY TARGET THEN INSERT ({col_list}) VALUES ({', '.join(f'src.{ident(c)}' for c in cols)})\n"
            f"OUTPUT $action, inserted.{ident(key_cols[0])};")

def apply_on_sqlite(rows):
    conn = _sqlite_amerimed()
    conn.executemany("INSERT INTO claims (claim_id, paid, status) VALUES (?, ?, ?) "
                     "ON CONFLICT (claim_id) DO UPDATE SET paid = excluded.paid, status = excluded.status", rows)
    return dict(conn.execute("SELECT claim_id, status FROM claims WHERE claim_id IN (?, ?)",
                             [r[0] for r in rows]).fetchall())

sql = merge_sql("claims", ["claim_id"], ["paid", "status"], 2)
print(sql)
assert sql.startswith("MERGE [claims] AS tgt USING (VALUES (%s, %s, %s), (%s, %s, %s)) AS src "
                      "([claim_id], [paid], [status])")
assert "WHEN MATCHED AND (tgt.[paid] <> src.[paid] OR tgt.[status] <> src.[status])" in sql
assert sql.rstrip().endswith("OUTPUT $action, inserted.[claim_id];") and sql.count("%s") == 6
try:
    merge_sql("claims; DROP TABLE x", ["claim_id"], ["paid"], 1)
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
assert apply_on_sqlite([("C-5005", 8010.0, "Paid"), ("C-5010", 0.0, "Pending")]) == {"C-5005": "Paid",
                                                                                      "C-5010": "Pending"}
```

Output:

```text
MERGE [claims] AS tgt USING (VALUES (%s, %s, %s), (%s, %s, %s)) AS src ([claim_id], [paid], [status])
ON tgt.[claim_id] = src.[claim_id]
WHEN MATCHED AND (tgt.[paid] <> src.[paid] OR tgt.[status] <> src.[status]) THEN UPDATE SET tgt.[paid] = src.[paid], tgt.[status] = src.[status]
WHEN NOT MATCHED BY TARGET THEN INSERT ([claim_id], [paid], [status]) VALUES (src.[claim_id], src.[paid], src.[status])
OUTPUT $action, inserted.[claim_id];
ValueError: bad identifier 'claims; DROP TABLE x'
```

### MS-E02 · Parameters (the 2,100-parameter limit and OPENJSON)

SQL Server allows at most **2,100 parameters** per statement, so `WHERE encounter_id IN (%s, %s, ...)` breaks for large
id lists. Write `ids_query(ids)` returning `(sql, params)`: up to 2,000 ids use a normal `IN` list; more ids are sent as
**one** JSON parameter and unpacked with `OPENJSON(%s) WITH (id int '$')`. Prove the strategy on the SQLite stand-in by
translating `OPENJSON(?)` to SQLite's equivalent `json_each(?)` (`value` column), and show both paths return the same
encounters.

Acceptance checks:

```python
import json
small_sql, small_params = ids_query([1001, 1003])
assert small_sql.endswith("IN (%s, %s)") and small_params == [1001, 1003]
big = list(range(1000, 6000))
big_sql, big_params = ids_query(big)
assert "OPENJSON(%s)" in big_sql and len(big_params) == 1 and json.loads(big_params[0])[:2] == [1000, 1001]
assert run_on_sqlite(small_sql, small_params) == [1001, 1003]
assert run_on_sqlite(big_sql, big_params) == list(range(1001, 1011))
```

```python
import json

LIMIT = 2000

def ids_query(ids):
    base = "SELECT encounter_id FROM encounters WHERE encounter_id IN "
    if len(ids) <= LIMIT:
        return base + "(" + ", ".join(["%s"] * len(ids)) + ")", list(ids)
    return base + "(SELECT id FROM OPENJSON(%s) WITH (id int '$'))", [json.dumps(list(ids))]

def run_on_sqlite(sql, params):
    portable = (sql.replace("OPENJSON(%s) WITH (id int '$')", "json_each(?)")
                   .replace("SELECT id FROM json_each", "SELECT value FROM json_each").replace("%s", "?"))
    return [r[0] for r in _sqlite_amerimed().execute(portable + " ORDER BY encounter_id", params)]

small_sql, small_params = ids_query([1001, 1003])
big = list(range(1000, 6000))
big_sql, big_params = ids_query(big)
print(small_sql)
print(big_sql, f"[{len(big_params[0])} characters of JSON]")
assert small_sql.endswith("IN (%s, %s)") and small_params == [1001, 1003]
assert "OPENJSON(%s)" in big_sql and len(big_params) == 1 and json.loads(big_params[0])[:2] == [1000, 1001]
assert run_on_sqlite(small_sql, small_params) == [1001, 1003]
assert run_on_sqlite(big_sql, big_params) == list(range(1001, 1011))
```

Output:

```text
SELECT encounter_id FROM encounters WHERE encounter_id IN (%s, %s)
SELECT encounter_id FROM encounters WHERE encounter_id IN (SELECT id FROM OPENJSON(%s) WITH (id int '$')) [30000 characters of JSON]
```

### MS-E03 · Stored procedures (output parameters, tested with a mock)

Write `patient_balance(conn, pid)` that calls the stored procedure `dbo.usp_PatientBalance @PatientId, @Balance OUTPUT`
with pymssql: `cursor.callproc("dbo.usp_PatientBalance", (pid, pymssql.output(float)))` returns the parameter tuple with
the output value filled in. Convert a `None` balance to `0.0`, raise `LookupError` when the procedure signals an unknown
patient (balance `-1`), and always close the cursor. Unit-test it **without SQL Server** using `unittest.mock`: check the
exact procedure name and that the second argument is a `pymssql.output` object. Include the T-SQL for the procedure in `PROC_SQL`, and write `fake_conn(result)` returning a
`MagicMock` connection whose cursor's `callproc` returns `result`.

Acceptance checks:

```python
import pymssql
conn = fake_conn(result=(101, 100.0))
assert patient_balance(conn, 101) == 100.0
args = conn.cursor.return_value.callproc.call_args.args
assert args[0] == "dbo.usp_PatientBalance" and args[1][0] == 101 and isinstance(args[1][1], pymssql.output)
assert patient_balance(fake_conn(result=(102, None)), 102) == 0.0
try:
    patient_balance(fake_conn(result=(999, -1.0)), 999); raise AssertionError
except LookupError:
    pass
assert conn.cursor.return_value.close.called and "CREATE OR ALTER PROCEDURE dbo.usp_PatientBalance" in PROC_SQL
```

```python
from unittest import mock
import pymssql

PROC_SQL = """
CREATE OR ALTER PROCEDURE dbo.usp_PatientBalance @PatientId INT, @Balance DECIMAL(12, 2) OUTPUT AS
BEGIN
    SET NOCOUNT ON;
    IF NOT EXISTS (SELECT 1 FROM dbo.patients WHERE patient_id = @PatientId) BEGIN SET @Balance = -1; RETURN; END
    SELECT @Balance = SUM(ISNULL(e.charge, 0)) - SUM(ISNULL(c.paid, 0))
    FROM dbo.encounters e LEFT JOIN dbo.claims c ON c.encounter_id = e.encounter_id
    WHERE e.patient_id = @PatientId;
END
"""

def patient_balance(conn, pid):
    cur = conn.cursor()
    try:
        _, balance = cur.callproc("dbo.usp_PatientBalance", (pid, pymssql.output(float)))
    finally:
        cur.close()
    if balance == -1:
        raise LookupError(f"unknown patient {pid}")
    return float(balance or 0.0)

def fake_conn(result):
    conn = mock.MagicMock()
    conn.cursor.return_value.callproc.return_value = result
    return conn

conn = fake_conn(result=(101, 100.0))
assert patient_balance(conn, 101) == 100.0
args = conn.cursor.return_value.callproc.call_args.args
print(args[0], args[1][0], type(args[1][1]).__name__)
assert args[0] == "dbo.usp_PatientBalance" and args[1][0] == 101 and isinstance(args[1][1], pymssql.output)
assert patient_balance(fake_conn(result=(102, None)), 102) == 0.0
try:
    patient_balance(fake_conn(result=(999, -1.0)), 999)
    raise AssertionError
except LookupError as e:
    print("LookupError:", e)
assert conn.cursor.return_value.close.called and "CREATE OR ALTER PROCEDURE dbo.usp_PatientBalance" in PROC_SQL
```

Output:

```text
dbo.usp_PatientBalance 101 output
LookupError: unknown patient 999
```

### MS-E04 · Identity values and OUTPUT (mapping client rows to new ids)

When inserting many new encounters, the app needs each new `encounter_id` **matched to the row it came from**.
`SCOPE_IDENTITY()` only returns the last id, and `OUTPUT inserted.encounter_id` does not guarantee row order. The
reliable pattern: send a client-side `ref` column, and `OUTPUT inserted.encounter_id, inserted.ref`. Write the T-SQL text,
then implement `insert_with_refs(conn, rows)` on the SQLite stand-in (`RETURNING encounter_id, ref`), returning
`{ref: new_id}`, and prove it is correct even if the returned order were shuffled.

Acceptance checks:

```python
conn = _sqlite_amerimed(); conn.execute("ALTER TABLE encounters ADD COLUMN ref TEXT")
rows = [{"ref": "tmp-a", "patient_id": 108, "type": "Outpatient"}, {"ref": "tmp-b", "patient_id": 104, "type": "Emergency"}]
ids = insert_with_refs(conn, rows, shuffle=True)
assert ids == {"tmp-a": 1011, "tmp-b": 1012}
assert conn.execute("SELECT patient_id FROM encounters WHERE encounter_id = ?", (ids["tmp-b"],)).fetchone()[0] == 104
assert "OUTPUT inserted.encounter_id, inserted.ref" in TSQL
```

```python
import random

TSQL = """
INSERT INTO dbo.encounters (patient_id, type, status, ref)
OUTPUT inserted.encounter_id, inserted.ref
VALUES (%s, %s, 'Open', %s), (%s, %s, 'Open', %s);
"""

def insert_with_refs(conn, rows, shuffle=False):
    values = ", ".join(["(?, ?, 'Open', ?)"] * len(rows))
    params = [v for r in rows for v in (r["patient_id"], r["type"], r["ref"])]
    returned = conn.execute(f"INSERT INTO encounters (patient_id, type, status, ref) VALUES {values} "
                            "RETURNING encounter_id, ref", params).fetchall()
    conn.commit()
    if shuffle:
        random.shuffle(returned)  # the mapping must not depend on order
    return {ref: new_id for new_id, ref in sorted(returned, key=lambda r: r[1])}

conn = _sqlite_amerimed()
conn.execute("ALTER TABLE encounters ADD COLUMN ref TEXT")
rows = [{"ref": "tmp-a", "patient_id": 108, "type": "Outpatient"},
        {"ref": "tmp-b", "patient_id": 104, "type": "Emergency"}]
ids = insert_with_refs(conn, rows, shuffle=True)
print(ids)
assert ids == {"tmp-a": 1011, "tmp-b": 1012}
assert conn.execute("SELECT patient_id FROM encounters WHERE encounter_id = ?", (ids["tmp-b"],)).fetchone()[0] == 104
assert "OUTPUT inserted.encounter_id, inserted.ref" in TSQL
```

Output:

```text
{'tmp-a': 1011, 'tmp-b': 1012}
```

### MS-E05 · Testing T-SQL locally (a small dialect translator)

Developers want to unit-test reporting queries written for SQL Server without a server. Write `to_sqlite(tsql)` that
translates a safe subset: `SELECT TOP n ...` -> `... LIMIT n`, `[identifier]` -> `"identifier"`, `ISNULL(` ->
`COALESCE(`, `GETDATE()` -> `CURRENT_TIMESTAMP`, `LEN(` -> `LENGTH(`, `+` string concatenation between quoted literals
and columns is **not** supported (raise `NotImplementedError` if `N'` literals appear). Run three translated reports on
the SQLite stand-in and check the results.

Acceptance checks:

```python
q1 = "SELECT TOP 3 [encounter_id], ISNULL([charge], 0) AS charge FROM [encounters] ORDER BY ISNULL([charge], 0) DESC"
assert to_sqlite(q1) == 'SELECT "encounter_id", COALESCE("charge", 0) AS charge FROM "encounters" ORDER BY COALESCE("charge", 0) DESC LIMIT 3'
conn = _sqlite_amerimed()
assert [r[0] for r in conn.execute(to_sqlite(q1))] == [1005, 1002, 1007]
q2 = "SELECT TOP 1 [name], LEN([name]) AS n FROM [patients] ORDER BY LEN([name]) DESC, [name]"
assert conn.execute(to_sqlite(q2)).fetchone() == ("Michael Brown", 13)
try:
    to_sqlite("SELECT N'x'"); raise AssertionError
except NotImplementedError:
    pass
```

```python
import re

def to_sqlite(tsql):
    if re.search(r"\bN'", tsql):
        raise NotImplementedError("N'...' literals are not supported")
    sql = tsql.strip().rstrip(";")
    top = re.match(r"(?is)SELECT\s+TOP\s+(\d+)\s+", sql)
    limit = None
    if top:
        limit = top[1]
        sql = "SELECT " + sql[top.end():]
    sql = re.sub(r"\[([A-Za-z_][A-Za-z0-9_ ]*)\]", r'"\1"', sql)
    sql = re.sub(r"(?i)\bISNULL\(", "COALESCE(", sql)
    sql = re.sub(r"(?i)\bLEN\(", "LENGTH(", sql)
    sql = re.sub(r"(?i)\bGETDATE\(\)", "CURRENT_TIMESTAMP", sql)
    return f"{sql} LIMIT {limit}" if limit else sql

q1 = "SELECT TOP 3 [encounter_id], ISNULL([charge], 0) AS charge FROM [encounters] ORDER BY ISNULL([charge], 0) DESC"
print(to_sqlite(q1))
assert to_sqlite(q1) == ('SELECT "encounter_id", COALESCE("charge", 0) AS charge FROM "encounters" '
                         'ORDER BY COALESCE("charge", 0) DESC LIMIT 3')
conn = _sqlite_amerimed()
assert [r[0] for r in conn.execute(to_sqlite(q1))] == [1005, 1002, 1007]
q2 = "SELECT TOP 1 [name], LEN([name]) AS n FROM [patients] ORDER BY LEN([name]) DESC, [name]"
print(conn.execute(to_sqlite(q2)).fetchone())
assert conn.execute(to_sqlite(q2)).fetchone() == ("Michael Brown", 13)
assert conn.execute(to_sqlite("SELECT GETDATE()")).fetchone()[0][:2] == "20"
try:
    to_sqlite("SELECT N'x'")
    raise AssertionError
except NotImplementedError as e:
    print("NotImplementedError:", e)
```

Output:

```text
SELECT "encounter_id", COALESCE("charge", 0) AS charge FROM "encounters" ORDER BY COALESCE("charge", 0) DESC LIMIT 3
('Michael Brown', 13)
NotImplementedError: N'...' literals are not supported
```
